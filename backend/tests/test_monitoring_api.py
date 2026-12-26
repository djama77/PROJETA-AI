from datetime import date
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models, domain_models, diagnostic_models, results_models, planning_models, budget_models, monitoring_models  # noqa: F401
from app.database import Base, get_db
from app.models import Membership, Organization, Project, User
from app.results_models import ProjectResult
from app.routers.monitoring import router as monitoring_router
from app.security import create_access_token


@pytest.fixture()
def monitoring_client(monkeypatch):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "monitoring-test-secret-key-at-least-32-characters")
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)
    with TestingSessionLocal() as db:
        org = Organization(name="Monitoring Organisation")
        db.add(org); db.flush()
        user = User(full_name="M&E Manager", email="monitoring@example.org", password_hash="hash", organization_id=org.id, is_active=True)
        db.add(user); db.flush()
        db.add(Membership(user_id=user.id, organization_id=org.id, role="admin", is_active=True))
        project = Project(title="Monitoring Project", stage="mise_en_oeuvre", organization_id=org.id, created_by_user_id=user.id)
        other = Project(title="Other Project", stage="idee", organization_id=org.id, created_by_user_id=user.id)
        db.add_all([project, other]); db.flush()
        result = ProjectResult(project_id=project.id, level="outcome", title="Insertion professionnelle")
        other_result = ProjectResult(project_id=other.id, level="outcome", title="Autre résultat")
        db.add_all([result, other_result]); db.commit()
        project_id, other_project_id = project.id, other.id
        result_id, other_result_id = result.id, other_result.id
        token = create_access_token(user.id, org.id, "admin")

    app = FastAPI()
    app.include_router(monitoring_router, prefix="/api/v1")
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, token, project_id, other_project_id, result_id, other_result_id
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def create_indicator(client, token, project_id, result_id=None):
    return client.post(f"/api/v1/projects/{project_id}/monitoring/indicators", headers={
        "Authorization": f"Bearer {token}"
    }, json={
        "result_id": result_id, "code": "IND-EMP-01", "name": "Jeunes insérés",
        "definition": "Nombre de jeunes diplômés ayant accédé à un emploi vérifié.",
        "unit": "personnes", "baseline": "10", "target": "50", "direction": "increase",
        "frequency": "quarterly", "verification_source": "Registre et attestations de l'employeur."
    })


def test_indicator_validation_and_verified_observation_drive_progress(monitoring_client):
    client, token, project_id, _, result_id, _ = monitoring_client
    headers = {"Authorization": f"Bearer {token}"}
    created = create_indicator(client, token, project_id, result_id)
    assert created.status_code == 201
    indicator_id = created.json()["id"]
    assert created.json()["status"] == "draft"
    blocked = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{indicator_id}/observations", headers=headers, json={
        "period_start": "2027-01-01", "period_end": "2027-03-31", "value": "30",
        "source_reference": "Rapport trimestriel fictif"
    })
    assert blocked.status_code == 409

    validated = client.post(f"/api/v1/monitoring/indicators/{indicator_id}/validate", headers=headers)
    assert validated.status_code == 200
    obs = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{indicator_id}/observations", headers=headers, json={
        "period_start": "2027-01-01", "period_end": "2027-03-31", "value": "30",
        "source_reference": "Rapport trimestriel fictif"
    })
    assert obs.status_code == 201
    assert obs.json()["progress_percent"] is None
    observation_id = obs.json()["observations"][0]["id"]
    reviewed = client.post(f"/api/v1/monitoring/observations/{observation_id}/review", headers=headers, json={
        "decision": "verified", "comment": "Source vérifiée."
    })
    assert reviewed.status_code == 200
    assert reviewed.json()["progress_percent"] == "50.00"
    summary = client.get(f"/api/v1/projects/{project_id}/monitoring", headers=headers).json()
    assert summary["summary"]["observations_verified"] == 1
    assert summary["summary"]["observations_pending"] == 0


def test_indicator_cannot_link_to_result_from_another_project(monitoring_client):
    client, token, project_id, _, _, other_result_id = monitoring_client
    response = create_indicator(client, token, project_id, other_result_id)
    assert response.status_code == 422


def test_indicator_code_must_be_unique_per_project(monitoring_client):
    client, token, project_id, *_ = monitoring_client
    assert create_indicator(client, token, project_id).status_code == 201
    assert create_indicator(client, token, project_id).status_code == 409


def test_observation_rejects_invalid_period_and_duplicate_period(monitoring_client):
    client, token, project_id, *_ = monitoring_client
    headers = {"Authorization": f"Bearer {token}"}
    indicator = create_indicator(client, token, project_id).json()
    client.post(f"/api/v1/monitoring/indicators/{indicator['id']}/validate", headers=headers)
    invalid = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{indicator['id']}/observations", headers=headers, json={
        "period_start": "2027-04-01", "period_end": "2027-03-31", "value": "25",
        "source_reference": "Source fictive"
    })
    assert invalid.status_code == 422
    payload = {"period_start": "2027-01-01", "period_end": "2027-03-31", "value": "25", "source_reference": "Source fictive"}
    assert client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{indicator['id']}/observations", headers=headers, json=payload).status_code == 201
    assert client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{indicator['id']}/observations", headers=headers, json=payload).status_code == 409


def test_decreasing_indicator_progress_uses_correct_direction(monitoring_client):
    client, token, project_id, *_ = monitoring_client
    headers = {"Authorization": f"Bearer {token}"}
    created = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators", headers=headers, json={
        "code": "IND-RET-01", "name": "Taux d'abandon", "definition": "Part des participants qui abandonnent le parcours.",
        "unit": "%", "baseline": "40", "target": "10", "direction": "decrease",
        "frequency": "quarterly", "verification_source": "Registre de présence."
    }).json()
    client.post(f"/api/v1/monitoring/indicators/{created['id']}/validate", headers=headers)
    observation = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{created['id']}/observations", headers=headers, json={
        "period_start": "2027-01-01", "period_end": "2027-03-31", "value": "25",
        "source_reference": "Rapport de suivi"
    }).json()
    obs_id = observation["observations"][0]["id"]
    reviewed = client.post(f"/api/v1/monitoring/observations/{obs_id}/review", headers=headers, json={"decision": "verified"})
    assert reviewed.json()["progress_percent"] == "50.00"
