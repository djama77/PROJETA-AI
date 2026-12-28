import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models, domain_models, diagnostic_models, results_models, planning_models, budget_models, monitoring_models, risk_governance_models  # noqa: F401
from app.database import Base, get_db
from app.models import Membership, Organization, Project, User
from app.domain_models import ProjectActivity
from app.planning_models import ProjectTask
from app.routers.risk_governance import router as governance_router
from app.security import create_access_token


@pytest.fixture()
def governance_client(monkeypatch):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "governance-test-secret-key-at-least-32-characters")
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)
    with TestingSession() as db:
        org = Organization(name="Governance organisation")
        foreign_org = Organization(name="Foreign governance organisation")
        db.add_all([org, foreign_org]); db.flush()
        admin = User(full_name="Governance Admin", email="gov-admin@example.test", password_hash="hash", organization_id=org.id, is_active=True)
        editor = User(full_name="Governance Editor", email="gov-editor@example.test", password_hash="hash", organization_id=org.id, is_active=True)
        foreign = User(full_name="Foreign Admin", email="foreign-gov@example.test", password_hash="hash", organization_id=foreign_org.id, is_active=True)
        db.add_all([admin, editor, foreign]); db.flush()
        db.add_all([
            Membership(user_id=admin.id, organization_id=org.id, role="admin", is_active=True),
            Membership(user_id=editor.id, organization_id=org.id, role="editor", is_active=True),
            Membership(user_id=foreign.id, organization_id=foreign_org.id, role="admin", is_active=True),
        ])
        project = Project(title="Governance project", stage="planification", organization_id=org.id, created_by_user_id=admin.id)
        other = Project(title="Other governance project", stage="planification", organization_id=org.id, created_by_user_id=admin.id)
        foreign_project = Project(title="Foreign governance project", stage="planification", organization_id=foreign_org.id, created_by_user_id=foreign.id)
        db.add_all([project, other, foreign_project]); db.flush()
        task = ProjectTask(project_id=project.id, title="Organiser la consultation")
        other_task = ProjectTask(project_id=other.id, title="Autre tâche")
        activity = ProjectActivity(project_id=project.id, title="Atelier régional")
        db.add_all([task, other_task, activity]); db.commit()
        project_id, other_project_id, foreign_project_id = project.id, other.id, foreign_project.id
        task_id, other_task_id, activity_id = task.id, other_task.id, activity.id
        admin_token = create_access_token(admin.id, org.id, "admin", admin.token_version)
        editor_token = create_access_token(editor.id, org.id, "editor", editor.token_version)
        foreign_token = create_access_token(foreign.id, foreign_org.id, "admin", foreign.token_version)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app = FastAPI()
    app.include_router(governance_router, prefix="/api/v1")
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, admin_token, editor_token, foreign_token, project_id, other_project_id, foreign_project_id, task_id, other_task_id, activity_id
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def risk_payload(code="RSK-01"):
    return {
        "code": code, "category": "operational", "title": "Retard de mobilisation des partenaires",
        "description": "Les partenaires peuvent ne pas être mobilisés selon le calendrier prévu.",
        "causes": "Disponibilités institutionnelles limitées.",
        "consequences": "Retard des activités et des résultats.",
        "probability": 4, "impact": 5,
        "mitigation": "Programmer les réunions et confirmer les engagements en amont.",
        "contingency": "Réorganiser le calendrier avec les partenaires.",
        "owner": "Coordonnateur du projet", "review_date": "2027-03-31"
    }


def test_risk_register_scores_and_review_history(governance_client):
    client, admin, editor, foreign, project_id, other_project_id, foreign_project_id, task_id, other_task_id, activity_id = governance_client
    created = client.post(f"/api/v1/projects/{project_id}/governance/risks", headers=auth(admin), json=risk_payload())
    assert created.status_code == 201
    assert created.json()["inherent_score"] == 20
    assert created.json()["inherent_level"] == "critique"
    assert created.json()["residual_score"] == 20
    risk_id = created.json()["id"]
    reviewed = client.post(f"/api/v1/projects/{project_id}/governance/risks/{risk_id}/review", headers=auth(admin), json={
        "residual_probability": 2, "residual_impact": 3, "status": "mitigating", "comment": "Mesures de prévention engagées."
    })
    assert reviewed.status_code == 200
    assert reviewed.json()["residual_score"] == 6
    assert reviewed.json()["residual_level"] == "modere"
    summary = client.get(f"/api/v1/projects/{project_id}/governance", headers=auth(admin)).json()["summary"]
    assert summary["risks_total"] == 1
    assert summary["risks_open"] == 1


def test_risk_codes_are_unique_and_scale_is_bounded(governance_client):
    client, admin, editor, foreign, project_id, other_project_id, foreign_project_id, task_id, other_task_id, activity_id = governance_client
    assert client.post(f"/api/v1/projects/{project_id}/governance/risks", headers=auth(admin), json=risk_payload()).status_code == 201
    duplicate = client.post(f"/api/v1/projects/{project_id}/governance/risks", headers=auth(admin), json=risk_payload())
    assert duplicate.status_code == 409
    invalid = client.post(f"/api/v1/projects/{project_id}/governance/risks", headers=auth(admin), json={**risk_payload("RSK-02"), "probability": 6})
    assert invalid.status_code == 422


def test_raci_checks_project_scope_and_single_accountable(governance_client):
    client, admin, _, _, project_id, _, _, task_id, other_task_id, activity_id = governance_client
    base = {"entity_type": "task", "entity_id": task_id, "responsibility_role": "A", "responsible_party": "Chef de projet"}
    first = client.post(f"/api/v1/projects/{project_id}/governance/responsibilities", headers=auth(admin), json=base)
    assert first.status_code == 201
    duplicate_a = client.post(f"/api/v1/projects/{project_id}/governance/responsibilities", headers=auth(admin), json={**base, "responsible_party": "Directeur"})
    assert duplicate_a.status_code == 409
    responsible = client.post(f"/api/v1/projects/{project_id}/governance/responsibilities", headers=auth(admin), json={**base, "responsibility_role": "R", "responsible_party": "Équipe technique"})
    assert responsible.status_code == 201
    wrong_project = client.post(f"/api/v1/projects/{project_id}/governance/responsibilities", headers=auth(admin), json={**base, "entity_id": other_task_id})
    assert wrong_project.status_code == 422
    activity_raci = client.post(f"/api/v1/projects/{project_id}/governance/responsibilities", headers=auth(admin), json={**base, "entity_type": "activity", "entity_id": activity_id})
    assert activity_raci.status_code == 201


def test_decisions_require_human_validation_and_reviewer_role(governance_client):
    client, admin, editor, foreign, project_id, other_project_id, foreign_project_id, task_id, other_task_id, activity_id = governance_client
    created = client.post(f"/api/v1/projects/{project_id}/governance/decisions", headers=auth(editor), json={
        "decision_date": "2027-01-15", "subject": "Validation du calendrier opérationnel",
        "decision": "Le comité valide le calendrier sous réserve du suivi mensuel.",
        "authority": "Comité de pilotage", "reference": "PV-COPIL-01"
    })
    assert created.status_code == 201
    decision_id = created.json()["id"]
    denied = client.post(f"/api/v1/projects/{project_id}/governance/decisions/{decision_id}/validate", headers=auth(editor), json={
        "decision": "validated", "comment": "Validation non autorisée par le rôle éditeur."
    })
    assert denied.status_code == 403
    approved = client.post(f"/api/v1/projects/{project_id}/governance/decisions/{decision_id}/validate", headers=auth(admin), json={
        "decision": "validated", "comment": "Procès-verbal examiné et décision confirmée."
    })
    assert approved.status_code == 200
    assert approved.json()["status"] == "validated"
    repeated = client.post(f"/api/v1/projects/{project_id}/governance/decisions/{decision_id}/validate", headers=auth(admin), json={
        "decision": "rejected", "comment": "Nouvel examen."
    })
    assert repeated.status_code == 409


def test_organization_isolation_and_authentication(governance_client):
    client, admin, _, foreign, project_id, _, foreign_project_id, *_ = governance_client
    assert client.get(f"/api/v1/projects/{foreign_project_id}/governance", headers=auth(admin)).status_code == 404
    assert client.get(f"/api/v1/projects/{project_id}/governance").status_code == 401
    assert client.get(f"/api/v1/projects/{foreign_project_id}/governance", headers=auth(foreign)).status_code == 200
