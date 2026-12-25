"""Add portfolio references, project versions and lifecycle history.

Revision ID: 20261225_0002
Revises: 20261225_0001
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect, text

revision = "20261225_0002"
down_revision = "20261225_0001"
branch_labels = None
depends_on = None


def _columns(table):
    return {column["name"] for column in inspect(op.get_bind()).get_columns(table)}


def upgrade():
    if "reference_code" not in _columns("projects"):
        with op.batch_alter_table("projects") as batch:
            batch.add_column(sa.Column("reference_code", sa.String(40), nullable=True))
    if "version_number" not in _columns("projects"):
        with op.batch_alter_table("projects") as batch:
            batch.add_column(sa.Column("version_number", sa.Integer(), nullable=False, server_default="1"))

    bind = op.get_bind()
    rows = bind.execute(text("SELECT id, organization_id, reference_code FROM projects")).mappings().all()
    for row in rows:
        if not row["reference_code"]:
            bind.execute(
                text("UPDATE projects SET reference_code = :code WHERE id = :id"),
                {"code": f"PRJ-{int(row['organization_id']):04d}-{int(row['id']):08d}", "id": row["id"]},
            )

    with op.batch_alter_table("projects") as batch:
        batch.alter_column("reference_code", existing_type=sa.String(40), nullable=False)
    op.create_index("uq_projects_org_reference_code", "projects", ["organization_id", "reference_code"], unique=True)

    if "project_versions" not in inspect(bind).get_table_names():
        op.create_table(
            "project_versions",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("version_number", sa.Integer(), nullable=False),
            sa.Column("snapshot", sa.Text(), nullable=False),
            sa.Column("change_summary", sa.String(500), nullable=False),
            sa.Column("created_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.UniqueConstraint("project_id", "version_number", name="uq_project_version_number"),
        )
        op.create_index("ix_project_versions_project_id", "project_versions", ["project_id"])

    if "project_lifecycle_events" not in inspect(bind).get_table_names():
        op.create_table(
            "project_lifecycle_events",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("from_stage", sa.String(40), nullable=False),
            sa.Column("to_stage", sa.String(40), nullable=False),
            sa.Column("reason", sa.String(1000), nullable=False),
            sa.Column("actor_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        )
        op.create_index("ix_project_lifecycle_events_project_id", "project_lifecycle_events", ["project_id"])

    # Seed a baseline version for every project that existed before this migration.
    projects = bind.execute(text("SELECT id, title, sector, location, description, stage, reference_code, version_number FROM projects")).mappings().all()
    for project in projects:
        existing = bind.execute(
            text("SELECT id FROM project_versions WHERE project_id = :project_id AND version_number = 1"),
            {"project_id": project["id"]},
        ).first()
        if existing is None:
            snapshot = {key: project[key] for key in ("id", "title", "sector", "location", "description", "stage", "reference_code", "version_number")}
            import json
            bind.execute(
                text("""INSERT INTO project_versions
                    (project_id, version_number, snapshot, change_summary, created_at)
                    VALUES (:project_id, 1, :snapshot, :summary, CURRENT_TIMESTAMP)"""),
                {"project_id": project["id"], "snapshot": json.dumps(snapshot, ensure_ascii=False), "summary": "Version initiale importée"},
            )


def downgrade():
    bind = op.get_bind()
    tables = set(inspect(bind).get_table_names())
    if "project_lifecycle_events" in tables:
        op.drop_table("project_lifecycle_events")
    if "project_versions" in tables:
        op.drop_table("project_versions")
    if "projects" in tables:
        indexes = {index["name"] for index in inspect(bind).get_indexes("projects")}
        if "uq_projects_org_reference_code" in indexes:
            op.drop_index("uq_projects_org_reference_code", table_name="projects")
        columns = _columns("projects")
        with op.batch_alter_table("projects") as batch:
            if "reference_code" in columns:
                batch.drop_column("reference_code")
            if "version_number" in columns:
                batch.drop_column("version_number")
