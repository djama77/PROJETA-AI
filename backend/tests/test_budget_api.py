from decimal import Decimal

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models, domain_models, diagnostic_models, results_models, planning_models, budget_models  # noqa: F401
from app.database import Base, get_db
from app.models import Membership, Organization, Project, User
from app.domain_models import ProjectActivity
from app.routers.budget import router as budget_router
from app.security import create_access_token


@pytest.fixture()
def budget_client(monkeypatch):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "budget-test-secret-key-at-least-32-characters")
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        org = Organization(name="Budget Organisation")
        db.add(org); db.flush()
        user = User(full_name="Budget Manager", email="budget@example.org", password_hash="hash", organization_id=org.id, is_active=True)
        db.add(user); db.flush()
        db.add(Membership(user_id=user.id, organization_id=org.id, role="admin", is_active=True))
        project = Project(title="Budget Project", stage="idee", organization_id=org.id, created_by_user_id=user.id)
        other_project = Project(title="Other Budget Project", stage="idee", organization_id=org.id, created_by_user_id=user.id)
        db.add_all([project, other_project]); db.flush()
        activity = ProjectActivity(project_id=project.id, title="Atelier de formation")
        other_activity = ProjectActivity(project_id=other_project.id, title="Autre activité")
        db.add_all([activity, other_activity]); db.commit()
        project_id, other_project_id = project.id, other_project.id
        activity_id, other_activity_id = activity.id, other_activity.id
        token = create_access_token(user.id, org.id, "admin")

    app = FastAPI()
    app.include_router(budget_router, prefix="/api/v1")

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, token, project_id, other_project_id, activity_id, other_activity_id
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_budget_line_uses_decimal_and_financing_totals(budget_client):
    client, token, project_id, _, activity_id, _ = budget_client
    headers = {"Authorization": f"Bearer {token}"}
    line = client.post(f"/api/v1/projects/{project_id}/budget/lines", headers=headers, json={
        "activity_id": activity_id, "code": "B-001", "category": "training",
        "label": "Location de salle", "quantity": "3", "unit": "jour",
        "unit_cost": "100.25", "currency": "DJF"
    })
    assert line.status_code == 201
    assert line.json()["amount"] == "300.75"

    source = client.post(f"/api/v1/projects/{project_id}/budget/funding-sources", headers=headers, json={
        "name": "Financement institutionnel", "expected_amount": "500.00", "secured_amount": "200.00"
    })
    assert source.status_code == 201
    assert source.json()["status"] == "partial"

    expenditure = client.post(f"/api/v1/projects/{project_id}/budget/expenditures", headers=headers, json={
        "budget_line_id": line.json()["id"], "funding_source_id": source.json()["id"],
        "reference": "DEP-001", "label": "Acompte salle", "expenditure_date": "2027-01-15",
        "amount": "100.00", "evidence_reference": "Facture fictive F-001"
    })
    assert expenditure.status_code == 201
    assert expenditure.json()["verification_status"] == "unverified"

    before_review = client.get(f"/api/v1/projects/{project_id}/budget", headers=headers).json()
    assert before_review["totals_by_currency"]["DJF"]["planned"] == "300.75"
    assert before_review["totals_by_currency"]["DJF"]["spent_verified"] == "0.00"

    reviewed = client.post(f"/api/v1/budget/expenditures/{expenditure.json()['id']}/review", headers=headers, json={
        "decision": "verified", "comment": "Pièce vérifiée."
    })
    assert reviewed.status_code == 200
    after_review = client.get(f"/api/v1/projects/{project_id}/budget", headers=headers).json()
    assert after_review["totals_by_currency"]["DJF"]["spent_verified"] == "100.00"
    variance = after_review["budget_variance_by_currency"]["DJF"]
    assert variance["planned"] == "300.75"
    assert variance["spent_verified"] == "100.00"
    assert variance["remaining_vs_verified_spend"] == "200.75"
    assert variance["execution_rate_percent"] == "33.25"
    assert variance["spent_unverified"] == "0.00"


def test_budget_rejects_funding_above_expected(budget_client):
    client, token, project_id, *_ = budget_client
    response = client.post(f"/api/v1/projects/{project_id}/budget/funding-sources", headers={
        "Authorization": f"Bearer {token}"
    }, json={"name": "Source", "expected_amount": "100", "secured_amount": "101"})
    assert response.status_code == 422


def test_budget_rejects_activity_from_another_project(budget_client):
    client, token, project_id, _, _, other_activity_id = budget_client
    response = client.post(f"/api/v1/projects/{project_id}/budget/lines", headers={
        "Authorization": f"Bearer {token}"
    }, json={"activity_id": other_activity_id, "label": "Ligne interdite", "unit_cost": "10"})
    assert response.status_code == 422


def test_budget_is_scoped_to_existing_project(budget_client):
    client, token, *_ = budget_client
    response = client.get("/api/v1/projects/999999/budget", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 404


def test_budget_line_requires_human_validation(budget_client):
    client, token, project_id, *_ = budget_client
    headers = {"Authorization": f"Bearer {token}"}
    created = client.post(f"/api/v1/projects/{project_id}/budget/lines", headers=headers, json={
        "label": "Équipement informatique", "quantity": "2", "unit_cost": "45000.00"
    })
    assert created.status_code == 201
    assert created.json()["status"] == "draft"
    validated = client.post(f"/api/v1/budget/lines/{created.json()['id']}/validate", headers=headers)
    assert validated.status_code == 200
    assert validated.json()["status"] == "validated"
    repeated = client.post(f"/api/v1/budget/lines/{created.json()['id']}/validate", headers=headers)
    assert repeated.status_code == 409


def test_expenditure_currency_must_match_related_records(budget_client):
    client, token, project_id, _, activity_id, _ = budget_client
    headers = {"Authorization": f"Bearer {token}"}
    line = client.post(f"/api/v1/projects/{project_id}/budget/lines", headers=headers, json={
        "label": "Location", "activity_id": activity_id, "unit_cost": "100", "currency": "DJF"
    }).json()
    response = client.post(f"/api/v1/projects/{project_id}/budget/expenditures", headers=headers, json={
        "budget_line_id": line["id"], "reference": "EXP-USD-01", "label": "Paiement",
        "expenditure_date": "2027-01-15", "amount": "10", "currency": "USD"
    })
    assert response.status_code == 422


def test_budget_variance_excludes_unverified_and_rejected_expenditures(budget_client):
    client, token, project_id, _, activity_id, _ = budget_client
    headers = {"Authorization": f"Bearer {token}"}
    line = client.post(f"/api/v1/projects/{project_id}/budget/lines", headers=headers, json={
        "activity_id": activity_id, "label": "Matériel", "quantity": "2", "unit_cost": "100"
    }).json()
    verified = client.post(f"/api/v1/projects/{project_id}/budget/expenditures", headers=headers, json={
        "budget_line_id": line["id"], "reference": "EXP-V", "label": "Achat vérifié",
        "expenditure_date": "2027-02-01", "amount": "50", "evidence_reference": "Pièce V"
    }).json()
    rejected = client.post(f"/api/v1/projects/{project_id}/budget/expenditures", headers=headers, json={
        "budget_line_id": line["id"], "reference": "EXP-R", "label": "Dépense rejetée",
        "expenditure_date": "2027-02-02", "amount": "10", "evidence_reference": "Pièce R"
    }).json()
    client.post(f"/api/v1/budget/expenditures/{verified['id']}/review", headers=headers, json={"decision": "verified"})
    client.post(f"/api/v1/budget/expenditures/{rejected['id']}/review", headers=headers, json={"decision": "rejected"})
    result = client.get(f"/api/v1/projects/{project_id}/budget", headers=headers).json()
    variance = result["budget_variance_by_currency"]["DJF"]
    assert variance["planned"] == "200.00"
    assert variance["spent_verified"] == "50.00"
    assert variance["spent_rejected"] == "10.00"
    assert variance["remaining_vs_verified_spend"] == "150.00"
    assert variance["execution_rate_percent"] == "25.00"
