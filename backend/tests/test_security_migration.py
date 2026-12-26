from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text


BACKEND_DIR = Path(__file__).resolve().parents[1]


def _upgrade(database_url, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    config.set_main_option("sqlalchemy.url", database_url)
    command.upgrade(config, "head")


def test_initial_migration_creates_schema_on_empty_database(tmp_path, monkeypatch):
    db_path = tmp_path / "empty.db"
    _upgrade(f"sqlite:///{db_path}", monkeypatch)

    engine = create_engine(f"sqlite:///{db_path}")
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    assert {
        "projects",
        "organizations",
        "users",
        "organization_memberships",
        "project_objectives",
        "project_activities",
        "budget_lines",
        "project_indicators",
        "indicator_observations",
        "project_risks",
        "ai_proposals",
        "audit_events",
        "alembic_version",
        "project_versions",
        "project_lifecycle_events",
        "project_diagnostics",
        "project_stakeholders",
        "project_needs",
        "project_results",
        "logframe_entries",
        "project_tasks",
        "task_dependencies",
    }.issubset(tables)
    project_columns = {column["name"]: column for column in inspector.get_columns("projects")}
    assert project_columns["organization_id"]["nullable"] is False
    assert "created_by_user_id" in project_columns
    assert project_columns["reference_code"]["nullable"] is False
    assert "version_number" in project_columns
    user_columns = {column["name"] for column in inspector.get_columns("users")}
    assert "token_version" in user_columns
    with engine.connect() as connection:
        count = connection.execute(text("SELECT COUNT(*) FROM organizations")).scalar_one()
        assert count == 1
    engine.dispose()


def test_initial_migration_preserves_existing_project_rows(tmp_path, monkeypatch):
    db_path = tmp_path / "legacy.db"
    url = f"sqlite:///{db_path}"
    engine = create_engine(url)
    with engine.begin() as connection:
        connection.execute(text("""
            CREATE TABLE projects (
                id INTEGER PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                sector VARCHAR(120),
                location VARCHAR(200),
                description TEXT,
                stage VARCHAR(40) NOT NULL DEFAULT 'idee',
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """))
        connection.execute(text(
            "INSERT INTO projects (id, title, stage) VALUES (17, 'Projet historique', 'idee')"
        ))
    engine.dispose()

    _upgrade(url, monkeypatch)

    engine = create_engine(url)
    with engine.connect() as connection:
        project = connection.execute(
            text("SELECT id, title, organization_id FROM projects WHERE id = 17")
        ).one()
        assert project.id == 17
        assert project.title == "Projet historique"
        assert project.organization_id is not None
        org_name = connection.execute(
            text("SELECT name FROM organizations WHERE id = :id"),
            {"id": project.organization_id},
        ).scalar_one()
        assert org_name == "Organisation historique PROJETA AI"
        reference_code = connection.execute(text("SELECT reference_code FROM projects WHERE id = 17")).scalar_one()
        assert reference_code == f"PRJ-{int(project.organization_id):04d}-00000017"
        version_count = connection.execute(text("SELECT COUNT(*) FROM project_versions WHERE project_id = 17")).scalar_one()
        assert version_count == 1
    engine.dispose()
