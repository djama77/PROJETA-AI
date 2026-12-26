import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models, domain_models, diagnostic_models, results_models, planning_models, budget_models, monitoring_models  # noqa: F401
from app.database import Base, get_db
from app.models import Membership, Organization, User
from app.routers.projects import router as projects_router
from app.routers.domain import router as domain_router
from app.routers.diagnostic import router as diagnostic_router
from app.routers.results import router as results_router
from app.routers.planning import router as planning_router
from app.routers.budget import router as budget_router
from app.routers.monitoring import router as monitoring_router
from app.security import create_access_token


@pytest.fixture()
def project_workflow_client(monkeypatch):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "workflow-test-secret-key-at-least-32-characters")
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        org = Organization(name="Workflow Test Organisation")
        db.add(org); db.flush()
        user = User(full_name="Workflow Admin", email="workflow@example.org", password_hash="hash",
                    organization_id=org.id, is_active=True)
        db.add(user); db.flush()
        db.add(Membership(user_id=user.id, organization_id=org.id, role="admin", is_active=True))
        db.commit()
        token = create_access_token(user.id, org.id, "admin")

    app = FastAPI()
    for router in (projects_router, domain_router, diagnostic_router, results_router,
                   planning_router, budget_router, monitoring_router):
        app.include_router(router, prefix="/api/v1")

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, token
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_project_can_progress_from_idea_to_verified_monitoring(project_workflow_client):
    client, token = project_workflow_client
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create the project and confirm its initial lifecycle state.
    created = client.post("/api/v1/projects", headers=headers, json={
        "title": "Accompagnement à l'insertion économique",
        "sector": "Insertion économique", "location": "Ali-Sabieh",
        "description": "Projet de démonstration avec données fictives."
    })
    assert created.status_code == 201
    project_id = created.json()["id"]
    assert created.json()["stage"] == "idee"

    # 2. Save and validate the diagnostic, needs and stakeholders.
    diagnostic = client.put(f"/api/v1/projects/{project_id}/diagnostic", headers=headers, json={
        "diagnostic": {
            "context_summary": "Contexte documenté de démonstration.",
            "problem_statement": "Accès insuffisant des bénéficiaires aux opportunités économiques."
        },
        "stakeholders": [{"name": "Service régional", "position": "supportive"}],
        "needs": [{"title": "Accompagnement professionnel", "priority": 5}]
    })
    assert diagnostic.status_code == 200
    assert client.post(f"/api/v1/projects/{project_id}/diagnostic/validate", headers=headers).status_code == 200
    transition = client.post(f"/api/v1/projects/{project_id}/transition", headers=headers, json={
        "to_stage": "diagnostic", "reason": "Diagnostic enregistré et validé pour le test."
    })
    assert transition.status_code == 200

    # 3. Link an objective, result and logical-framework entry.
    objective = client.post("/api/v1/objectives", headers=headers, json={
        "project_id": project_id, "level": "specific",
        "title": "Améliorer l'accès aux opportunités économiques."
    })
    assert objective.status_code == 201
    result = client.post(f"/api/v1/projects/{project_id}/results", headers=headers, json={
        "objective_id": objective.json()["id"], "level": "outcome",
        "title": "Bénéficiaires accompagnés vers l'emploi."
    })
    assert result.status_code == 201
    logframe = client.post(f"/api/v1/projects/{project_id}/logframe", headers=headers, json={
        "objective_id": objective.json()["id"], "result_id": result.json()["id"],
        "level": "outcome", "narrative": "Les bénéficiaires accèdent à des opportunités.",
        "indicators": "Nombre de bénéficiaires insérés",
        "means_of_verification": "Registre vérifié"
    })
    assert logframe.status_code == 201

    # 4. Create WBS tasks and calculate the critical path.
    task_a = client.post(f"/api/v1/projects/{project_id}/tasks", headers=headers, json={
        "code": "1", "title": "Diagnostic opérationnel", "duration_days": 5
    })
    task_b = client.post(f"/api/v1/projects/{project_id}/tasks", headers=headers, json={
        "code": "2", "title": "Accompagnement", "duration_days": 10
    })
    assert task_a.status_code == 201 and task_b.status_code == 201
    dependency = client.post(f"/api/v1/projects/{project_id}/dependencies", headers=headers, json={
        "predecessor_task_id": task_a.json()["id"], "successor_task_id": task_b.json()["id"],
        "dependency_type": "FS"
    })
    assert dependency.status_code == 201
    gantt = client.get(f"/api/v1/projects/{project_id}/gantt", headers=headers)
    assert gantt.status_code == 200
    assert gantt.json()["critical_path"]["project_duration_days"] == 15

    # 5. Connect a budget line to an activity and calculate variance after review.
    activity = client.post("/api/v1/activities", headers=headers, json={
        "project_id": project_id, "objective_id": objective.json()["id"],
        "title": "Atelier d'accompagnement"
    })
    assert activity.status_code == 201
    line = client.post(f"/api/v1/projects/{project_id}/budget/lines", headers=headers, json={
        "activity_id": activity.json()["id"], "label": "Organisation des ateliers",
        "quantity": "2", "unit_cost": "1000", "currency": "DJF"
    })
    assert line.status_code == 201
    expenditure = client.post(f"/api/v1/projects/{project_id}/budget/expenditures", headers=headers, json={
        "budget_line_id": line.json()["id"], "reference": "TEST-DEP-001",
        "label": "Dépense de démonstration", "expenditure_date": "2027-03-15",
        "amount": "500", "currency": "DJF", "evidence_reference": "Pièce fictive de test"
    })
    assert expenditure.status_code == 201
    reviewed = client.post(f"/api/v1/budget/expenditures/{expenditure.json()['id']}/review", headers=headers, json={
        "decision": "verified", "comment": "Vérification de recette automatisée."
    })
    assert reviewed.status_code == 200
    budget = client.get(f"/api/v1/projects/{project_id}/budget", headers=headers).json()
    assert budget["budget_variance_by_currency"]["DJF"]["remaining_vs_verified_spend"] == "1500.00"

    # 6. Define, validate, observe and verify an indicator with a disaggregation.
    indicator = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators", headers=headers, json={
        "result_id": result.json()["id"], "logframe_entry_id": logframe.json()["id"],
        "code": "INS-001", "name": "Bénéficiaires insérés",
        "definition": "Nombre de bénéficiaires dont l'insertion est vérifiée.",
        "unit": "personnes", "baseline": "0", "target": "20",
        "direction": "increase", "frequency": "quarterly",
        "verification_source": "Registre vérifié", "disaggregation": "sexe"
    })
    assert indicator.status_code == 201
    indicator_id = indicator.json()["id"]
    assert client.post(f"/api/v1/monitoring/indicators/{indicator_id}/validate", headers=headers).status_code == 200
    observation = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{indicator_id}/observations", headers=headers, json={
        "period_start": "2027-01-01", "period_end": "2027-03-31", "value": "10",
        "disaggregation_values": {"femmes": "6", "hommes": "4"},
        "source_reference": "Rapport de démonstration"
    })
    assert observation.status_code == 201
    observation_id = observation.json()["observations"][0]["id"]
    verified = client.post(f"/api/v1/monitoring/observations/{observation_id}/review", headers=headers, json={
        "decision": "verified", "comment": "Observation vérifiée par le test."
    })
    assert verified.status_code == 200
    assert verified.json()["progress_percent"] == "50.00"
    assert verified.json()["observations"][0]["disaggregation_values"] == {"femmes": "6", "hommes": "4"}
