import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models, domain_models  # noqa: F401
from app.database import Base, get_db
from app.domain_models import (
    AIProposal, BudgetLine, IndicatorObservation, ProjectActivity,
    ProjectIndicator, ProjectObjective, ProjectRisk,
)
from app.models import Membership, Organization, Project, User
from app.routers.projects import router as projects_router
from app.routers.domain import router as domain_router
from app.routers.dashboard import router as dashboard_router
from app.routers.auth import router as auth_router
from app.security import create_access_token, hash_password


@pytest.fixture()
def secured_client(monkeypatch):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "test-secret-key-with-at-least-32-characters")
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        org_a = Organization(name="Organisation A")
        org_b = Organization(name="Organisation B")
        db.add_all([org_a, org_b])
        db.flush()

        user_a = User(
            full_name="Lecteur A", email="lecteur-a@example.org",
            password_hash="test-hash", organization_id=org_a.id, is_active=True,
        )
        user_b = User(
            full_name="Lecteur B", email="lecteur-b@example.org",
            password_hash="test-hash", organization_id=org_b.id, is_active=True,
        )
        db.add_all([user_a, user_b])
        db.flush()
        db.add_all([
            Membership(user_id=user_a.id, organization_id=org_a.id, role="admin", is_active=True),
            Membership(user_id=user_b.id, organization_id=org_b.id, role="admin", is_active=True),
        ])
        project_a = Project(title="Projet A", stage="idee", organization_id=org_a.id, created_by_user_id=user_a.id)
        project_b = Project(title="Projet B", stage="idee", organization_id=org_b.id, created_by_user_id=user_b.id)
        db.add_all([project_a, project_b])
        db.flush()

        objective_b = ProjectObjective(project_id=project_b.id, title="Objectif B")
        activity_b = ProjectActivity(project_id=project_b.id, title="Activité B")
        indicator_b = ProjectIndicator(project_id=project_b.id, name="Indicateur B")
        risk_b = ProjectRisk(project_id=project_b.id, title="Risque B")
        proposal_b = AIProposal(
            project_id=project_b.id, module="planning", proposal_type="suggestion",
            content="Proposition de test", status="pending_review",
        )
        db.add_all([objective_b, activity_b, indicator_b, risk_b, proposal_b])
        db.flush()
        budget_b = BudgetLine(project_id=project_b.id, label="Ligne B", quantity=1, unit_cost=10, currency="DJF")
        db.add(budget_b)
        db.commit()

        ids = {
            "user_a": user_a.id,
            "org_a": org_a.id,
            "project_a": project_a.id,
            "project_b": project_b.id,
            "objective_b": objective_b.id,
            "activity_b": activity_b.id,
            "indicator_b": indicator_b.id,
            "risk_b": risk_b.id,
            "proposal_b": proposal_b.id,
        }
        token_a = create_access_token(user_a.id, org_a.id, "admin")

    app = FastAPI()
    app.include_router(projects_router, prefix="/api/v1")
    app.include_router(domain_router, prefix="/api/v1")
    app.include_router(dashboard_router, prefix="/api/v1")
    app.include_router(auth_router, prefix="/api/v1")

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    app.state.testing_session = TestingSessionLocal
    with TestClient(app) as client:
        yield client, token_a, ids

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.mark.parametrize(
    "path_key",
    [
        "project",
        "objectives",
        "activities",
        "budget",
        "indicators",
        "risks",
        "dashboard",
    ],
)
def test_user_cannot_read_another_organizations_project(secured_client, path_key):
    client, token, ids = secured_client
    paths = {
        "project": f"/api/v1/projects/{ids['project_b']}",
        "objectives": f"/api/v1/projects/{ids['project_b']}/objectives",
        "activities": f"/api/v1/projects/{ids['project_b']}/activities",
        "budget": f"/api/v1/projects/{ids['project_b']}/budget",
        "indicators": f"/api/v1/projects/{ids['project_b']}/indicators",
        "risks": f"/api/v1/projects/{ids['project_b']}/risks",
        "dashboard": f"/api/v1/projects/{ids['project_b']}/dashboard",
    }
    response = client.get(paths[path_key], headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


@pytest.mark.parametrize(
    ("path", "payload"),
    [
        ("/api/v1/objectives", {"project_id": "project_b", "title": "Objectif créé"}),
        ("/api/v1/activities", {"project_id": "project_b", "title": "Activité créée"}),
        ("/api/v1/budget-lines", {"project_id": "project_b", "label": "Budget créé"}),
        ("/api/v1/indicators", {"project_id": "project_b", "name": "Indicateur créé"}),
        ("/api/v1/risks", {"project_id": "project_b", "title": "Risque créé"}),
        ("/api/v1/ai/proposals", {"project_id": "project_b", "module": "planning", "proposal_type": "suggestion", "content": "Texte"}),
    ],
)
def test_user_cannot_create_records_in_another_organizations_project(secured_client, path, payload):
    client, token, ids = secured_client
    body = {key: (ids[value] if value == "project_b" else value) for key, value in payload.items()}
    response = client.post(path, json=body, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


def test_user_cannot_add_observation_to_another_organizations_indicator(secured_client):
    client, token, ids = secured_client
    response = client.post(
        "/api/v1/indicator-observations",
        json={"indicator_id": ids["indicator_b"], "value": 1, "observed_at": "2026-12-25"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 404


def test_user_cannot_review_another_organizations_ai_proposal(secured_client):
    client, token, ids = secured_client
    response = client.post(
        f"/api/v1/ai/proposals/{ids['proposal_b']}/review",
        json={"decision": "accepted"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 404


def test_logout_revokes_existing_access_token(secured_client):
    client, token, _ids = secured_client
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 200
    logout = client.post("/api/v1/auth/logout", headers=headers)
    assert logout.status_code == 204
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401


def test_login_returns_authenticated_account_and_role(secured_client):
    client, _token, ids = secured_client
    with client.app.state.testing_session() as db:
        user = db.get(User, ids["user_a"])
        user.password_hash = hash_password("MotDePasseTest-A-2026!")
        db.commit()
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "lecteur-a@example.org", "password": "MotDePasseTest-A-2026!"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["user"]["email"] == "lecteur-a@example.org"
    assert data["role"] == "admin"
    profile = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert profile.status_code == 200
    assert profile.json()["organization_id"] > 0


def test_viewer_can_read_own_project_but_cannot_create_project(secured_client):
    client, _token, ids = secured_client
    from app.models import Membership

    # Change the authoritative database membership role, not a client-supplied role.
    with client.app.state.testing_session() as db:
        membership = db.query(Membership).filter(Membership.user_id == ids["user_a"]).one()
        membership.role = "viewer"
        db.commit()

    viewer_token = create_access_token(ids["user_a"], ids["org_a"], "admin")
    headers = {"Authorization": f"Bearer {viewer_token}"}
    own_project = client.get(f"/api/v1/projects/{ids['project_a']}", headers=headers)
    assert own_project.status_code == 200
    create = client.post(
        "/api/v1/projects",
        json={"title": "Projet interdit", "stage": "idee"},
        headers=headers,
    )
    assert create.status_code == 403
    foreign_project = client.get(f"/api/v1/projects/{ids['project_b']}", headers=headers)
    assert foreign_project.status_code == 404


def test_project_creation_assigns_reference_and_initial_version(secured_client):
    client, token, _ids = secured_client
    response = client.post(
        "/api/v1/projects",
        json={"title": "Projet portefeuille", "sector": "Education", "stage": "idee"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    project = response.json()
    assert project["reference_code"].startswith("PRJ-")
    assert project["version_number"] == 1
    versions = client.get(
        f"/api/v1/projects/{project['id']}/versions",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert versions.status_code == 200
    assert len(versions.json()) == 1
    assert versions.json()[0]["change_summary"] == "Création du projet"


def test_project_update_creates_version_and_rejects_stale_version(secured_client):
    client, token, _ids = secured_client
    headers = {"Authorization": f"Bearer {token}"}
    created = client.post(
        "/api/v1/projects",
        json={"title": "Projet versionné"},
        headers=headers,
    )
    project = created.json()
    updated = client.patch(
        f"/api/v1/projects/{project['id']}",
        json={"title": "Projet versionné modifié", "expected_version": 1, "change_summary": "Correction du titre"},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["version_number"] == 2
    stale = client.patch(
        f"/api/v1/projects/{project['id']}",
        json={"title": "Modification obsolète", "expected_version": 1},
        headers=headers,
    )
    assert stale.status_code == 409
    versions = client.get(f"/api/v1/projects/{project['id']}/versions", headers=headers)
    assert len(versions.json()) == 2


def test_project_lifecycle_only_allows_validated_transitions(secured_client):
    client, token, _ids = secured_client
    headers = {"Authorization": f"Bearer {token}"}
    created = client.post("/api/v1/projects", json={"title": "Projet cycle de vie"}, headers=headers)
    project_id = created.json()["id"]

    moved = client.post(
        f"/api/v1/projects/{project_id}/transition",
        json={"to_stage": "diagnostic", "reason": "Le cadrage initial est terminé."},
        headers=headers,
    )
    assert moved.status_code == 200
    assert moved.json()["stage"] == "diagnostic"
    assert moved.json()["version_number"] == 2

    forbidden = client.post(
        f"/api/v1/projects/{project_id}/transition",
        json={"to_stage": "cloture", "reason": "Tentative de saut d'étapes non autorisée."},
        headers=headers,
    )
    assert forbidden.status_code == 409

    history = client.get(f"/api/v1/projects/{project_id}/lifecycle", headers=headers)
    assert history.status_code == 200
    assert len(history.json()) == 1
    assert history.json()[0]["from_stage"] == "idee"
    assert history.json()[0]["to_stage"] == "diagnostic"


def test_portfolio_is_filtered_by_organization_and_stage(secured_client):
    client, token, _ids = secured_client
    response = client.get("/api/v1/projects/portfolio?stage=idee", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["counts_by_stage"] == {"idee": 1}
    assert all(item["title"] == "Projet A" for item in data["items"])


def test_project_beyond_idea_cannot_be_physically_deleted(secured_client):
    client, token, _ids = secured_client
    headers = {"Authorization": f"Bearer {token}"}
    created = client.post("/api/v1/projects", json={"title": "Projet non supprimable"}, headers=headers)
    project_id = created.json()["id"]
    moved = client.post(
        f"/api/v1/projects/{project_id}/transition",
        json={"to_stage": "diagnostic", "reason": "Le diagnostic démarre officiellement."},
        headers=headers,
    )
    assert moved.status_code == 200
    deleted = client.delete(f"/api/v1/projects/{project_id}", headers=headers)
    assert deleted.status_code == 409


def test_project_transition_requires_project_manager_role(secured_client):
    client, _token, ids = secured_client
    with client.app.state.testing_session() as db:
        membership = db.query(Membership).filter(Membership.user_id == ids["user_a"]).one()
        membership.role = "viewer"
        db.commit()
    viewer_token = create_access_token(ids["user_a"], ids["org_a"], "admin")
    response = client.post(
        f"/api/v1/projects/{ids['project_a']}/transition",
        json={"to_stage": "diagnostic", "reason": "Passage en diagnostic demandé."},
        headers={"Authorization": f"Bearer {viewer_token}"},
    )
    assert response.status_code == 403


def test_foreign_organization_cannot_read_project_version_or_lifecycle_history(secured_client):
    client, token, ids = secured_client
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get(f"/api/v1/projects/{ids['project_b']}/versions", headers=headers).status_code == 404
    assert client.get(f"/api/v1/projects/{ids['project_b']}/lifecycle", headers=headers).status_code == 404


def test_portfolio_search_and_pagination_are_scoped_to_organization(secured_client):
    client, token, _ids = secured_client
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/api/v1/projects/portfolio?q=Projet%20A&limit=1&offset=0", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "Projet A"
