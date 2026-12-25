import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import Base
from app import models, domain_models  # noqa: F401 - register all mapped tables
from app.domain_models import ProjectObjective, ProjectActivity
from app.models import Organization, Project, User
from app.routers.domain import ensure_activity_in_project, ensure_objective_in_project


@pytest.fixture()
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        organization = Organization(name="Organisation de test")
        session.add(organization)
        session.flush()
        user = User(
            full_name="Utilisateur test",
            email="test@example.org",
            password_hash="test-hash",
            organization_id=organization.id,
            is_active=True,
        )
        session.add(user)
        session.flush()
        first = Project(title="Projet A", stage="idee", organization_id=organization.id, created_by_user_id=user.id)
        second = Project(title="Projet B", stage="idee", organization_id=organization.id, created_by_user_id=user.id)
        session.add_all([first, second])
        session.flush()

        objective = ProjectObjective(project_id=first.id, title="Objectif A")
        activity = ProjectActivity(project_id=first.id, title="Activité A")
        session.add_all([objective, activity])
        session.commit()

        ids = {
            "first_project": first.id,
            "second_project": second.id,
            "objective": objective.id,
            "activity": activity.id,
        }
        yield session, ids, user
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_objective_is_valid_only_for_its_own_project(db):
    session, ids, user = db
    assert ensure_objective_in_project(
        session, ids["objective"], ids["first_project"], user
    ).id == ids["objective"]

    with pytest.raises(HTTPException) as error:
        ensure_objective_in_project(
            session, ids["objective"], ids["second_project"], user
        )
    assert error.value.status_code == 404


def test_activity_is_valid_only_for_its_own_project(db):
    session, ids, user = db
    assert ensure_activity_in_project(
        session, ids["activity"], ids["first_project"], user
    ).id == ids["activity"]

    with pytest.raises(HTTPException) as error:
        ensure_activity_in_project(
            session, ids["activity"], ids["second_project"], user
        )
    assert error.value.status_code == 404
