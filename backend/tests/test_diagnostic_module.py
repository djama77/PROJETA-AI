import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Organization, User, Membership, Project
from app.security import create_access_token, hash_password

@pytest.fixture
def diagnostic_workspace(monkeypatch):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "test-secret-key-with-at-least-32-characters")
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    with TestingSession() as db:
        org = Organization(name="Organisation test diagnostic")
        db.add(org); db.flush()
        user = User(organization_id=org.id, full_name="Test User", email="diagnostic@example.test", password_hash=hash_password("Correct-Horse-Battery-42"), is_active=True)
        db.add(user); db.flush()
        db.add(Membership(user_id=user.id, organization_id=org.id, role="project_manager", is_active=True))
        project = Project(organization_id=org.id, created_by_user_id=user.id, title="Projet diagnostic", reference_code="PRJ-TEST-0001", version_number=1, stage="diagnostic")
        foreign_org = Organization(name="Organisation étrangère")
        db.add(foreign_org); db.flush()
        foreign_project = Project(organization_id=foreign_org.id, title="Projet externe", reference_code="PRJ-TEST-0002", version_number=1, stage="diagnostic")
        db.add_all([project, foreign_project]); db.commit()
        token = create_access_token(user.id, org.id, "project_manager", user.token_version)
        project_id, foreign_project_id = project.id, foreign_project.id

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, token, project_id, foreign_project_id
    app.dependency_overrides.clear()
    engine.dispose()

def headers(token):
    return {"Authorization": "Bearer " + token}

def test_diagnostic_item_is_saved_with_source_and_unverified_status(diagnostic_workspace):
    client, token, project_id, _ = diagnostic_workspace
    response = client.post("/api/v1/diagnostic/items", headers=headers(token), json={
        "project_id": project_id, "category": "problem", "title": "Accès limité à la formation",
        "description": "Constat issu du diagnostic documentaire.",
        "evidence": "Extrait à contrôler avant validation.",
        "source_document": "Rapport régional.pdf", "source_locator": "page 14"
    })
    assert response.status_code == 201
    assert response.json()["verification_status"] == "to_verify"
    listing = client.get(f"/api/v1/projects/{project_id}/diagnostic", headers=headers(token))
    assert listing.status_code == 200
    assert listing.json()["items"][0]["source_locator"] == "page 14"

def test_diagnostic_supports_stakeholders_and_needs(diagnostic_workspace):
    client, token, project_id, _ = diagnostic_workspace
    stakeholder = client.post("/api/v1/diagnostic/stakeholders", headers=headers(token), json={
        "project_id": project_id, "name": "Service régional", "stakeholder_type": "institution", "influence": 4
    })
    need = client.post("/api/v1/diagnostic/needs", headers=headers(token), json={
        "project_id": project_id, "target_group": "Jeunes diplômés", "need": "Accompagnement à l'insertion", "priority": 5
    })
    assert stakeholder.status_code == 201
    assert need.status_code == 201
    result = client.get(f"/api/v1/projects/{project_id}/diagnostic", headers=headers(token)).json()
    assert len(result["stakeholders"]) == 1
    assert len(result["needs"]) == 1

def test_diagnostic_cannot_access_another_organizations_project(diagnostic_workspace):
    client, token, _, foreign_project_id = diagnostic_workspace
    response = client.get(f"/api/v1/projects/{foreign_project_id}/diagnostic", headers=headers(token))
    assert response.status_code == 404
    create = client.post("/api/v1/diagnostic/items", headers=headers(token), json={
        "project_id": foreign_project_id, "category": "problem", "title": "Tentative inter-organisation"
    })
    assert create.status_code == 404
