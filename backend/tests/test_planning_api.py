import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models, domain_models, diagnostic_models, results_models, planning_models  # noqa: F401
from app.database import Base, get_db
from app.models import Membership, Organization, Project, User
from app.routers.planning import router as planning_router
from app.security import create_access_token


@pytest.fixture()
def planning_client(monkeypatch):
    monkeypatch.setenv("PROJETA_SECRET_KEY", "planning-test-secret-key-at-least-32-characters")
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        org = Organization(name="Planning Organisation")
        db.add(org); db.flush()
        user = User(full_name="Planner", email="planner@example.org", password_hash="hash", organization_id=org.id, is_active=True)
        db.add(user); db.flush()
        db.add(Membership(user_id=user.id, organization_id=org.id, role="admin", is_active=True))
        project = Project(title="Planning Project", stage="idee", organization_id=org.id, created_by_user_id=user.id)
        other_project = Project(title="Other Planning Project", stage="idee", organization_id=org.id, created_by_user_id=user.id)
        db.add_all([project, other_project]); db.commit()
        project_id, other_project_id = project.id, other_project.id
        token = create_access_token(user.id, org.id, "admin")

    app = FastAPI()
    app.include_router(planning_router, prefix="/api/v1")
    def override_get_db():
        db = TestingSessionLocal()
        try: yield db
        finally: db.close()
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, token, project_id, other_project_id
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_create_wbs_tasks_and_gantt_summary(planning_client):
    client, token, project_id, _ = planning_client
    headers = {"Authorization": f"Bearer {token}"}
    parent = client.post(f"/api/v1/projects/{project_id}/tasks", json={
        "code": "1", "title": "Préparation du projet", "start_date": "2027-01-01", "end_date": "2027-01-10"
    }, headers=headers)
    assert parent.status_code == 201
    child = client.post(f"/api/v1/projects/{project_id}/tasks", json={
        "parent_task_id": parent.json()["id"], "code": "1.1", "title": "Réaliser le diagnostic",
        "start_date": "2027-01-02", "end_date": "2027-01-05", "progress": 25
    }, headers=headers)
    assert child.status_code == 201
    gantt = client.get(f"/api/v1/projects/{project_id}/gantt", headers=headers)
    assert gantt.status_code == 200
    assert gantt.json()["schedule"]["start_date"] == "2027-01-01"
    assert gantt.json()["schedule"]["end_date"] == "2027-01-10"
    assert gantt.json()["schedule"]["dated_tasks"] == 2


def test_dependencies_reject_self_links_and_cycles(planning_client):
    client, token, project_id, _ = planning_client
    headers = {"Authorization": f"Bearer {token}"}
    tasks = []
    for title in ["Tâche A", "Tâche B", "Tâche C"]:
        response = client.post(f"/api/v1/projects/{project_id}/tasks", json={"title": title}, headers=headers)
        assert response.status_code == 201
        tasks.append(response.json()["id"])

    first = client.post(f"/api/v1/projects/{project_id}/dependencies", json={
        "predecessor_task_id": tasks[0], "successor_task_id": tasks[1], "dependency_type": "FS"
    }, headers=headers)
    assert first.status_code == 201
    duplicate = client.post(f"/api/v1/projects/{project_id}/dependencies", json={
        "predecessor_task_id": tasks[0], "successor_task_id": tasks[1], "dependency_type": "FS"
    }, headers=headers)
    assert duplicate.status_code == 409
    self_link = client.post(f"/api/v1/projects/{project_id}/dependencies", json={
        "predecessor_task_id": tasks[2], "successor_task_id": tasks[2]
    }, headers=headers)
    assert self_link.status_code == 422
    cycle = client.post(f"/api/v1/projects/{project_id}/dependencies", json={
        "predecessor_task_id": tasks[1], "successor_task_id": tasks[0]
    }, headers=headers)
    assert cycle.status_code == 409


def test_task_dates_are_validated(planning_client):
    client, token, project_id, _ = planning_client
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post(f"/api/v1/projects/{project_id}/tasks", json={
        "title": "Dates incohérentes", "start_date": "2027-02-10", "end_date": "2027-02-01"
    }, headers=headers)
    assert response.status_code == 422

def test_task_and_dependency_relationships_stay_inside_the_project(planning_client):
    client, token, project_id, other_project_id = planning_client
    headers = {"Authorization": f"Bearer {token}"}
    own = client.post(f"/api/v1/projects/{project_id}/tasks", json={"title": "Tâche projet A"}, headers=headers)
    other = client.post(f"/api/v1/projects/{other_project_id}/tasks", json={"title": "Tâche projet B"}, headers=headers)
    assert own.status_code == 201
    assert other.status_code == 201
    response = client.post(f"/api/v1/projects/{project_id}/dependencies", json={
        "predecessor_task_id": own.json()["id"], "successor_task_id": other.json()["id"]
    }, headers=headers)
    assert response.status_code == 422

def test_duplicate_wbs_code_is_rejected(planning_client):
    client, token, project_id, _ = planning_client
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"code": "2.1", "title": "Première tâche"}
    first = client.post(f"/api/v1/projects/{project_id}/tasks", json=payload, headers=headers)
    second = client.post(f"/api/v1/projects/{project_id}/tasks", json={**payload, "title": "Deuxième tâche"}, headers=headers)
    assert first.status_code == 201
    assert second.status_code == 409

def test_duplicate_dependency_is_rejected(planning_client):
    client, token, project_id, _ = planning_client
    headers = {"Authorization": f"Bearer {token}"}
    a = client.post(f"/api/v1/projects/{project_id}/tasks", json={"title": "Tâche source"}, headers=headers).json()["id"]
    b = client.post(f"/api/v1/projects/{project_id}/tasks", json={"title": "Tâche cible"}, headers=headers).json()["id"]
    payload = {"predecessor_task_id": a, "successor_task_id": b, "dependency_type": "FS"}
    assert client.post(f"/api/v1/projects/{project_id}/dependencies", json=payload, headers=headers).status_code == 201
    assert client.post(f"/api/v1/projects/{project_id}/dependencies", json=payload, headers=headers).status_code == 409


def test_gantt_calculates_critical_path_and_slack(planning_client):
    client, token, project_id, _ = planning_client
    headers = {"Authorization": f"Bearer {token}"}
    tasks = {}
    for code, title, duration in [("A", "Diagnostic", 3), ("B", "Conception", 4), ("C", "Validation", 2), ("D", "Communication", 1)]:
        response = client.post(f"/api/v1/projects/{project_id}/tasks", json={
            "code": code, "title": title, "duration_days": duration
        }, headers=headers)
        assert response.status_code == 201
        tasks[code] = response.json()["id"]

    for pred, succ in [("A", "B"), ("B", "C")]:
        response = client.post(f"/api/v1/projects/{project_id}/dependencies", json={
            "predecessor_task_id": tasks[pred], "successor_task_id": tasks[succ],
            "dependency_type": "FS", "lag_days": 0
        }, headers=headers)
        assert response.status_code == 201

    gantt = client.get(f"/api/v1/projects/{project_id}/gantt", headers=headers)
    assert gantt.status_code == 200
    critical = gantt.json()["critical_path"]
    assert critical["available"] is True
    assert critical["project_duration_days"] == 9
    assert set(critical["critical_task_ids"]) == {tasks["A"], tasks["B"], tasks["C"]}
    slack = {row["task_id"]: row["slack_days"] for row in critical["tasks"]}
    assert slack[tasks["D"]] == 8
