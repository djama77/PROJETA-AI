import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import Base
from app import models, domain_models  # noqa: F401 - register all mapped tables
from app.domain_models import ProjectObjective, ProjectActivity
from app.models import Project
from app.routers.domain import ensure_activity_in_project, ensure_objective_in_project


@pytest.fixture()
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        first = Project(title="Projet A", stage="idee")
        second = Project(title="Projet B", stage="idee")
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
        yield session, ids
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_objective_is_valid_only_for_its_own_project(db):
    session, ids = db
    assert ensure_objective_in_project(
        session, ids["objective"], ids["first_project"]
    ).id == ids["objective"]

    with pytest.raises(HTTPException) as error:
        ensure_objective_in_project(
            session, ids["objective"], ids["second_project"]
        )
    assert error.value.status_code == 404


def test_activity_is_valid_only_for_its_own_project(db):
    session, ids = db
    assert ensure_activity_in_project(
        session, ids["activity"], ids["first_project"]
    ).id == ids["activity"]

    with pytest.raises(HTTPException) as error:
        ensure_activity_in_project(
            session, ids["activity"], ids["second_project"]
        )
    assert error.value.status_code == 404
