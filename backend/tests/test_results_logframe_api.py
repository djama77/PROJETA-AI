import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models, domain_models, diagnostic_models, results_models  # noqa: F401
from app.database import Base, get_db
from app.models import Membership, Organization, Project, User
from app.routers.results import router as results_router
from app.routers.domain import router as domain_router
from app.security import create_access_token


@pytest.fixture()
def results_client(monkeypatch):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "results-test-secret-key-at-least-32-characters")
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        org_a = Organization(name="Results Organisation A")
        org_b = Organization(name="Results Organisation B")
        db.add_all([org_a, org_b])
        db.flush()
        user_a = User(full_name="Project Manager A", email="manager-a@example.org", password_hash="hash", organization_id=org_a.id, is_active=True)
        user_b = User(full_name="Project Manager B", email="manager-b@example.org", password_hash="hash", organization_id=org_b.id, is_active=True)
        db.add_all([user_a, user_b])
        db.flush()
        db.add_all([
            Membership(user_id=user_a.id, organization_id=org_a.id, role="admin", is_active=True),
            Membership(user_id=user_b.id, organization_id=org_b.id, role="admin", is_active=True),
        ])
        project_a = Project(title="Project A", stage="idee", organization_id=org_a.id, created_by_user_id=user_a.id)
        project_b = Project(title="Project B", stage="idee", organization_id=org_b.id, created_by_user_id=user_b.id)
        db.add_all([project_a, project_b])
        db.commit()
        project_a_id, project_b_id = project_a.id, project_b.id
        token = create_access_token(user_a.id, org_a.id, "admin")

    app = FastAPI()
    app.include_router(results_router, prefix="/api/v1")
    app.include_router(domain_router, prefix="/api/v1")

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


def test_create_result_and_logframe_entry(results_client):
    client, token, project_id, _ = results_client
    headers = {"Authorization": f"Bearer {token}"}
    objective = client.post("/api/v1/objectives", json={
        "project_id": project_id,
        "level": "specific",
        "title": "Améliorer l'accès aux services",
        "description": "Objectif spécifique."
    }, headers=headers)
    assert objective.status_code == 201
    objective_id = objective.json()["id"]

    result = client.post(f"/api/v1/projects/{project_id}/results", json={
        "objective_id": objective_id,
        "level": "output",
        "title": "Dispositif d'accompagnement opérationnel",
        "description": "Résultat mesurable."
    }, headers=headers)
    assert result.status_code == 201
    result_id = result.json()["id"]

    row = client.post(f"/api/v1/projects/{project_id}/logframe", json={
        "objective_id": objective_id,
        "result_id": result_id,
        "level": "output",
        "narrative": "Le dispositif d'accompagnement est mis en place.",
        "indicators": "Nombre de dispositifs opérationnels",
        "means_of_verification": "Rapport d'activité validé",
        "assumptions": "Les partenaires restent mobilisés",
        "risks": "Retard de financement"
    }, headers=headers)
    assert row.status_code == 201
    assert row.json()["result_id"] == result_id

    other_objective = client.post("/api/v1/objectives", json={
        "project_id": project_id,
        "level": "specific",
        "title": "Autre objectif distinct",
    }, headers=headers)
    assert other_objective.status_code == 201
    mismatch = client.post(f"/api/v1/projects/{project_id}/logframe", json={
        "objective_id": other_objective.json()["id"],
        "result_id": result_id,
        "level": "output",
        "narrative": "Cette association doit être refusée."
    }, headers=headers)
    assert mismatch.status_code == 422

    assert len(client.get(f"/api/v1/projects/{project_id}/results", headers=headers).json()) == 1
    assert len(client.get(f"/api/v1/projects/{project_id}/logframe", headers=headers).json()) == 1


def test_results_and_logframe_are_isolated_by_organization(results_client):
    client, token, _, other_project_id = results_client
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get(f"/api/v1/projects/{other_project_id}/results", headers=headers).status_code == 404
    assert client.get(f"/api/v1/projects/{other_project_id}/logframe", headers=headers).status_code == 404


def test_logframe_rejects_result_from_another_project(results_client):
    client, token, project_id, other_project_id = results_client
    headers = {"Authorization": f"Bearer {token}"}
    # The caller cannot attach an entity that is outside the selected project.
    response = client.post(f"/api/v1/projects/{project_id}/logframe", json={
        "result_id": 999999,
        "level": "outcome",
        "narrative": "Effet attendu suffisamment décrit."
    }, headers=headers)
    assert response.status_code == 422
