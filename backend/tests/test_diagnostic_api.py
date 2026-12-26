import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models, domain_models, diagnostic_models  # noqa: F401
from app.database import Base, get_db
from app.models import Membership, Organization, Project, User
from app.routers.diagnostic import router as diagnostic_router
from app.security import create_access_token


@pytest.fixture()
def diagnostic_client(monkeypatch):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "diagnostic-test-secret-key-at-least-32-characters")
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        org_a = Organization(name="Diagnostic Organisation A")
        org_b = Organization(name="Diagnostic Organisation B")
        db.add_all([org_a, org_b])
        db.flush()
        user_a = User(full_name="Gestionnaire A", email="gestionnaire-a@example.org", password_hash="hash", organization_id=org_a.id, is_active=True)
        user_b = User(full_name="Gestionnaire B", email="gestionnaire-b@example.org", password_hash="hash", organization_id=org_b.id, is_active=True)
        db.add_all([user_a, user_b])
        db.flush()
        db.add_all([
            Membership(user_id=user_a.id, organization_id=org_a.id, role="admin", is_active=True),
            Membership(user_id=user_b.id, organization_id=org_b.id, role="admin", is_active=True),
        ])
        project_a = Project(title="Projet diagnostic A", stage="idee", organization_id=org_a.id, created_by_user_id=user_a.id)
        project_b = Project(title="Projet diagnostic B", stage="idee", organization_id=org_b.id, created_by_user_id=user_b.id)
        db.add_all([project_a, project_b])
        db.commit()
        project_a_id, project_b_id = project_a.id, project_b.id
        token = create_access_token(user_a.id, org_a.id, "admin")

    app = FastAPI()
    app.include_router(diagnostic_router, prefix="/api/v1")

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, token, project_a_id, project_b_id

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_diagnostic_workspace_can_be_saved_and_read(diagnostic_client):
    client, token, project_id, _ = diagnostic_client
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "diagnostic": {
            "context_summary": "Contexte régional documenté.",
            "problem_statement": "Accès limité aux opportunités économiques.",
            "problem_causes": "Causes à approfondir.",
            "target_groups": "Groupes cibles à préciser.",
            "evidence_notes": "Rapport institutionnel, page 12."
        },
        "stakeholders": [{
            "name": "Service régional",
            "category": "Institution publique",
            "interest_level": 4,
            "influence_level": 5,
            "position": "supportive",
            "expectations": "Coordination",
            "contribution": "Données et expertise",
            "engagement_strategy": "Réunions de travail"
        }],
        "needs": [{
            "title": "Accès à l'information",
            "description": "Besoin identifié à confirmer.",
            "target_group": "Public cible",
            "priority": 4,
            "evidence": "Source à vérifier"
        }]
    }
    saved = client.put(f"/api/v1/projects/{project_id}/diagnostic", json=payload, headers=headers)
    assert saved.status_code == 200
    body = saved.json()
    assert body["diagnostic"]["status"] == "draft"
    assert body["stakeholders"][0]["name"] == "Service régional"
    assert body["needs"][0]["title"] == "Accès à l'information"

    read = client.get(f"/api/v1/projects/{project_id}/diagnostic", headers=headers)
    assert read.status_code == 200
    assert read.json()["diagnostic"]["problem_statement"] == "Accès limité aux opportunités économiques."


def test_diagnostic_isolation_between_organizations(diagnostic_client):
    client, token, _, other_project_id = diagnostic_client
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get(f"/api/v1/projects/{other_project_id}/diagnostic", headers=headers)
    assert response.status_code == 404


def test_diagnostic_requires_context_and_problem_before_validation(diagnostic_client):
    client, token, project_id, _ = diagnostic_client
    headers = {"Authorization": f"Bearer {token}"}
    client.put(
        f"/api/v1/projects/{project_id}/diagnostic",
        json={"diagnostic": {}, "stakeholders": [], "needs": []},
        headers=headers,
    )
    response = client.post(f"/api/v1/projects/{project_id}/diagnostic/validate", headers=headers)
    assert response.status_code == 422


def test_diagnostic_validation_requires_complete_core_fields(diagnostic_client):
    client, token, project_id, _ = diagnostic_client
    headers = {"Authorization": f"Bearer {token}"}
    client.put(
        f"/api/v1/projects/{project_id}/diagnostic",
        json={"diagnostic": {"context_summary": "Contexte."}, "stakeholders": [], "needs": []},
        headers=headers,
    )
    response = client.post(f"/api/v1/projects/{project_id}/diagnostic/validate", headers=headers)
    assert response.status_code == 422
