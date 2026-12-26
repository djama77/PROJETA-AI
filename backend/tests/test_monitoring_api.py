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
        foreign_org = Organization(name="Foreign Monitoring Organisation")
        db.add_all([org, foreign_org]); db.flush()
        user = User(full_name="M&E Manager", email="monitoring@example.org", password_hash="hash", organization_id=org.id, is_active=True)
        editor_user = User(full_name="Project Editor", email="editor-monitoring@example.org", password_hash="hash", organization_id=org.id, is_active=True)
        foreign_user = User(full_name="Foreign Manager", email="foreign-monitoring@example.org", password_hash="hash", organization_id=foreign_org.id, is_active=True)
        db.add_all([user, editor_user, foreign_user]); db.flush()
        db.add_all([
            Membership(user_id=user.id, organization_id=org.id, role="admin", is_active=True),
            Membership(user_id=editor_user.id, organization_id=org.id, role="editor", is_active=True),
            Membership(user_id=foreign_user.id, organization_id=foreign_org.id, role="admin", is_active=True),
        ])
        project = Project(title="Monitoring Project", stage="mise_en_oeuvre", organization_id=org.id, created_by_user_id=user.id)
        other = Project(title="Other Project", stage="idee", organization_id=org.id, created_by_user_id=user.id)
        foreign_project = Project(title="Foreign Project", stage="idee", organization_id=foreign_org.id, created_by_user_id=foreign_user.id)
        db.add_all([project, other, foreign_project]); db.flush()
        result = ProjectResult(project_id=project.id, level="outcome", title="Insertion professionnelle")
        other_result = ProjectResult(project_id=other.id, level="outcome", title="Autre résultat")
        db.add_all([result, other_result]); db.commit()
        project_id, other_project_id, foreign_project_id = project.id, other.id, foreign_project.id
        result_id, other_result_id = result.id, other_result.id
        token = create_access_token(user.id, org.id, "admin")
        editor_token = create_access_token(editor_user.id, org.id, "editor")
        foreign_token = create_access_token(foreign_user.id, foreign_org.id, "admin")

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
        yield client, token, project_id, other_project_id, result_id, other_result_id, foreign_token, foreign_project_id, editor_token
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
    client, token, project_id, _, result_id, *_ = monitoring_client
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
    client, token, project_id, _, _, other_result_id, *_ = monitoring_client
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



def test_monitoring_data_is_isolated_between_organizations(monitoring_client):
    client, token, project_id, _, _, _, foreign_token, foreign_project_id, *_ = monitoring_client
    own_headers = {"Authorization": f"Bearer {token}"}
    foreign_headers = {"Authorization": f"Bearer {foreign_token}"}

    created = create_indicator(client, token, project_id)
    assert created.status_code == 201
    indicator_id = created.json()["id"]

    # The foreign organization cannot read this project's monitoring workspace.
    response = client.get(f"/api/v1/projects/{project_id}/monitoring", headers=foreign_headers)
    assert response.status_code == 404

    # Nor can it validate an indicator belonging to the first organization.
    response = client.post(f"/api/v1/monitoring/indicators/{indicator_id}/validate", headers=foreign_headers)
    assert response.status_code == 404

    # Each organization can access only its own project workspace.
    assert client.get(f"/api/v1/projects/{foreign_project_id}/monitoring", headers=foreign_headers).status_code == 200
    assert client.get(f"/api/v1/projects/{foreign_project_id}/monitoring", headers=own_headers).status_code == 404


def test_only_authorized_roles_can_validate_indicator(monitoring_client):
    client, token, project_id, *_rest, editor_token = monitoring_client
    created = create_indicator(client, token, project_id)
    assert created.status_code == 201
    indicator_id = created.json()["id"]

    response = client.post(f"/api/v1/monitoring/indicators/{indicator_id}/validate", headers={
        "Authorization": f"Bearer {editor_token}"
    })
    assert response.status_code == 403


def test_disaggregated_observation_is_persisted_and_returned(monitoring_client):
    client, token, project_id, *_ = monitoring_client
    headers = {"Authorization": f"Bearer {token}"}
    indicator_response = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators", headers=headers, json={
        "code": "IND-EMP-02", "name": "Insertion ventilée par sexe",
        "definition": "Nombre de bénéficiaires insérés, ventilé par sexe.",
        "unit": "personnes", "baseline": "0", "target": "30",
        "direction": "increase", "frequency": "quarterly",
        "verification_source": "Registre de suivi vérifié.",
        "disaggregation": "sexe"
    })
    assert indicator_response.status_code == 201
    indicator_id = indicator_response.json()["id"]
    assert client.post(f"/api/v1/monitoring/indicators/{indicator_id}/validate", headers=headers).status_code == 200

    observation = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{indicator_id}/observations", headers=headers, json={
        "period_start": "2027-01-01", "period_end": "2027-03-31", "value": "12",
        "disaggregation_values": {"femmes": "7", "hommes": "5"},
        "source_reference": "Rapport trimestriel ventilé."
    })
    assert observation.status_code == 201
    returned = observation.json()["observations"][0]["disaggregation_values"]
    assert returned == {"femmes": "7", "hommes": "5"}


def test_disaggregation_requires_indicator_dimension(monitoring_client):
    client, token, project_id, *_ = monitoring_client
    headers = {"Authorization": f"Bearer {token}"}
    indicator = create_indicator(client, token, project_id).json()
    client.post(f"/api/v1/monitoring/indicators/{indicator['id']}/validate", headers=headers)
    response = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{indicator['id']}/observations", headers=headers, json={
        "period_start": "2027-01-01", "period_end": "2027-03-31", "value": "12",
        "disaggregation_values": {"femmes": "7", "hommes": "5"},
        "source_reference": "Rapport trimestriel."
    })
    assert response.status_code == 422


def test_rejected_observation_does_not_drive_indicator_progress(monitoring_client):
    client, token, project_id, *_ = monitoring_client
    headers = {"Authorization": f"Bearer {token}"}
    indicator = create_indicator(client, token, project_id).json()
    indicator_id = indicator["id"]
    assert client.post(f"/api/v1/monitoring/indicators/{indicator_id}/validate", headers=headers).status_code == 200
    observation = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{indicator_id}/observations", headers=headers, json={
        "period_start": "2027-01-01", "period_end": "2027-03-31", "value": "30",
        "source_reference": "Rapport transmis pour vérification."
    })
    assert observation.status_code == 201
    observation_id = observation.json()["observations"][0]["id"]
    rejected = client.post(f"/api/v1/monitoring/observations/{observation_id}/review", headers=headers, json={
        "decision": "rejected", "comment": "Pièce justificative insuffisante."
    })
    assert rejected.status_code == 200
    assert rejected.json()["progress_percent"] is None
    assert rejected.json()["latest_verified_value"] is None
    assert rejected.json()["observations"][0]["verification_status"] == "rejected"


def test_foreign_organization_cannot_review_observation(monitoring_client):
    client, token, project_id, _, _, _, foreign_token, *_ = monitoring_client
    own_headers = {"Authorization": f"Bearer {token}"}
    foreign_headers = {"Authorization": f"Bearer {foreign_token}"}
    indicator = create_indicator(client, token, project_id).json()
    indicator_id = indicator["id"]
    assert client.post(f"/api/v1/monitoring/indicators/{indicator_id}/validate", headers=own_headers).status_code == 200
    observation = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{indicator_id}/observations", headers=own_headers, json={
        "period_start": "2027-01-01", "period_end": "2027-03-31", "value": "20",
        "source_reference": "Rapport interne."
    })
    observation_id = observation.json()["observations"][0]["id"]
    response = client.post(f"/api/v1/monitoring/observations/{observation_id}/review", headers=foreign_headers, json={
        "decision": "verified"
    })
    assert response.status_code == 404


@pytest.mark.parametrize("values", [
    {},
    {"femmes": "-1", "hommes": "3"},
    {"": "2"},
    {"   ": "2"},
])
def test_invalid_disaggregation_values_are_rejected(monitoring_client, values):
    client, token, project_id, *_ = monitoring_client
    headers = {"Authorization": f"Bearer {token}"}
    indicator = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators", headers=headers, json={
        "code": "IND-VAL-01", "name": "Bénéficiaires ventilés",
        "definition": "Nombre de bénéficiaires ventilés selon une dimension définie.",
        "unit": "personnes", "target": "20", "verification_source": "Registre vérifié.",
        "disaggregation": "sexe"
    }).json()
    assert client.post(f"/api/v1/monitoring/indicators/{indicator['id']}/validate", headers=headers).status_code == 200
    response = client.post(f"/api/v1/projects/{project_id}/monitoring/indicators/{indicator['id']}/observations", headers=headers, json={
        "period_start": "2027-01-01", "period_end": "2027-03-31", "value": "5",
        "disaggregation_values": values, "source_reference": "Rapport ventilé."
    })
    assert response.status_code == 422
