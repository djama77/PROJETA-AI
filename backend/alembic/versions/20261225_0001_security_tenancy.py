"""Create the application baseline and add deterministic organization tenancy.

Revision ID: 20261225_0001
Revises:
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect, text

revision = "20261225_0001"
down_revision = None
branch_labels = None
depends_on = None


def _tables():
    return set(inspect(op.get_bind()).get_table_names())


def _columns(table):
    return {column["name"] for column in inspect(op.get_bind()).get_columns(table)}


def _create_legacy_application_tables():
    """Create the pre-tenancy application schema explicitly on an empty database."""
    tables = _tables()
    if "projects" not in tables:
        op.create_table(
            "projects",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("title", sa.String(200), nullable=False),
            sa.Column("sector", sa.String(120)),
            sa.Column("location", sa.String(200)),
            sa.Column("description", sa.Text()),
            sa.Column("stage", sa.String(40), nullable=False, server_default="idee"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        )
        op.create_index("ix_projects_id", "projects", ["id"])
        op.create_index("ix_projects_title", "projects", ["title"])

    definitions = [
        ("project_objectives", [
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("level", sa.String(30), server_default="specific"),
            sa.Column("title", sa.String(300), nullable=False),
            sa.Column("description", sa.Text()),
            sa.Column("status", sa.String(30), server_default="draft"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        ], ["project_id"]),
        ("project_activities", [
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("objective_id", sa.Integer(), sa.ForeignKey("project_objectives.id")),
            sa.Column("title", sa.String(300), nullable=False),
            sa.Column("description", sa.Text()),
            sa.Column("responsible", sa.String(200)),
            sa.Column("start_date", sa.String(10)),
            sa.Column("end_date", sa.String(10)),
            sa.Column("status", sa.String(30), server_default="planned"),
            sa.Column("progress", sa.Float(), server_default="0"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        ], ["project_id"]),
        ("budget_lines", [
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("activity_id", sa.Integer(), sa.ForeignKey("project_activities.id")),
            sa.Column("label", sa.String(300), nullable=False),
            sa.Column("category", sa.String(100), server_default="other"),
            sa.Column("quantity", sa.Float(), server_default="1"),
            sa.Column("unit_cost", sa.Float(), server_default="0"),
            sa.Column("currency", sa.String(3), server_default="DJF"),
            sa.Column("funding_source", sa.String(200)),
            sa.Column("status", sa.String(30), server_default="draft"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        ], ["project_id"]),
        ("project_indicators", [
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("code", sa.String(80)),
            sa.Column("name", sa.String(300), nullable=False),
            sa.Column("definition", sa.Text()),
            sa.Column("unit", sa.String(80), server_default="number"),
            sa.Column("baseline", sa.Float()),
            sa.Column("target", sa.Float()),
            sa.Column("frequency", sa.String(50), server_default="quarterly"),
            sa.Column("source", sa.Text()),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        ], ["project_id"]),
        ("indicator_observations", [
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("indicator_id", sa.Integer(), sa.ForeignKey("project_indicators.id", ondelete="CASCADE"), nullable=False),
            sa.Column("value", sa.Float(), nullable=False),
            sa.Column("observed_at", sa.String(10), nullable=False),
            sa.Column("source_reference", sa.Text()),
            sa.Column("verification_status", sa.String(30), server_default="unverified"),
            sa.Column("entered_by", sa.String(200)),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        ], ["indicator_id"]),
        ("project_risks", [
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("title", sa.String(300), nullable=False),
            sa.Column("description", sa.Text()),
            sa.Column("probability", sa.Integer(), server_default="1"),
            sa.Column("impact", sa.Integer(), server_default="1"),
            sa.Column("mitigation", sa.Text()),
            sa.Column("owner", sa.String(200)),
            sa.Column("status", sa.String(30), server_default="open"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        ], ["project_id"]),
        ("ai_proposals", [
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("module", sa.String(80), nullable=False),
            sa.Column("proposal_type", sa.String(80), nullable=False),
            sa.Column("content", sa.Text(), nullable=False),
            sa.Column("sources", sa.Text()),
            sa.Column("status", sa.String(30), server_default="pending_review"),
            sa.Column("reviewed_by", sa.String(200)),
            sa.Column("review_comment", sa.Text()),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
            sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        ], ["project_id"]),
        ("audit_events", [
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("entity_type", sa.String(80), nullable=False),
            sa.Column("entity_id", sa.Integer(), nullable=False),
            sa.Column("action", sa.String(40), nullable=False),
            sa.Column("actor", sa.String(200), server_default="system"),
            sa.Column("details", sa.Text()),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        ], ["project_id", "entity_type", "entity_id"]),
    ]
    for name, columns, indexed in definitions:
        if name not in _tables():
            op.create_table(name, *columns)
        for column in indexed:
            index_name = f"ix_{name}_{column}"
            if index_name not in {i["name"] for i in inspect(op.get_bind()).get_indexes(name)}:
                op.create_index(index_name, name, [column])


def upgrade():
    bind = op.get_bind()
    _create_legacy_application_tables()
    tables = _tables()

    if "organizations" not in tables:
        op.create_table(
            "organizations",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("name", sa.String(180), nullable=False, unique=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        )
        op.create_index("ix_organizations_name", "organizations", ["name"])

    if "users" not in _tables():
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
            sa.Column("full_name", sa.String(180), nullable=False),
            sa.Column("email", sa.String(254), nullable=False, unique=True),
            sa.Column("password_hash", sa.String(255), nullable=False),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("token_version", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        )
        op.create_index("ix_users_organization_id", "users", ["organization_id"])
        op.create_index("ix_users_email", "users", ["email"])

    if "token_version" not in _columns("users"):
        with op.batch_alter_table("users") as batch:
            batch.add_column(sa.Column("token_version", sa.Integer(), nullable=False, server_default="0"))

    if "organization_memberships" not in _tables():
        op.create_table(
            "organization_memberships",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
            sa.Column("role", sa.String(40), nullable=False, server_default="viewer"),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.UniqueConstraint("user_id", "organization_id", name="uq_membership_user_org"),
        )
        op.create_index("ix_organization_memberships_user_id", "organization_memberships", ["user_id"])
        op.create_index("ix_organization_memberships_organization_id", "organization_memberships", ["organization_id"])

    project_columns = _columns("projects")
    if "organization_id" not in project_columns:
        with op.batch_alter_table("projects") as batch:
            batch.add_column(sa.Column("organization_id", sa.Integer(), nullable=True))
            batch.create_foreign_key("fk_projects_organization_id", "organizations", ["organization_id"], ["id"], ondelete="RESTRICT")
        op.create_index("ix_projects_organization_id", "projects", ["organization_id"])

    if "created_by_user_id" not in _columns("projects"):
        with op.batch_alter_table("projects") as batch:
            batch.add_column(sa.Column("created_by_user_id", sa.Integer(), nullable=True))
            batch.create_foreign_key("fk_projects_created_by_user_id", "users", ["created_by_user_id"], ["id"], ondelete="RESTRICT")
        op.create_index("ix_projects_created_by_user_id", "projects", ["created_by_user_id"])

    organization_name = "Organisation historique PROJETA AI"
    existing = bind.execute(
        text("SELECT id FROM organizations WHERE name = :name"),
        {"name": organization_name},
    ).first()
    if existing is None:
        bind.execute(
            text("INSERT INTO organizations (name, created_at) VALUES (:name, CURRENT_TIMESTAMP)"),
            {"name": organization_name},
        )
        organization_id = bind.execute(
            text("SELECT id FROM organizations WHERE name = :name"),
            {"name": organization_name},
        ).scalar_one()
    else:
        organization_id = existing[0]

    bind.execute(
        text("UPDATE projects SET organization_id = :organization_id WHERE organization_id IS NULL"),
        {"organization_id": organization_id},
    )
    with op.batch_alter_table("projects") as batch:
        batch.alter_column("organization_id", existing_type=sa.Integer(), nullable=False)


def downgrade():
    # Keep project and domain data intact. Remove only the tenancy columns and
    # identity tables introduced by this revision.
    if "projects" in _tables():
        project_columns = _columns("projects")
        if "created_by_user_id" in project_columns:
            with op.batch_alter_table("projects") as batch:
                batch.drop_constraint("fk_projects_created_by_user_id", type_="foreignkey")
                batch.drop_column("created_by_user_id")
            op.drop_index("ix_projects_created_by_user_id", table_name="projects")
        if "organization_id" in _columns("projects"):
            with op.batch_alter_table("projects") as batch:
                batch.drop_constraint("fk_projects_organization_id", type_="foreignkey")
                batch.drop_column("organization_id")
            op.drop_index("ix_projects_organization_id", table_name="projects")
    for table in ("organization_memberships", "users", "organizations"):
        if table in _tables():
            op.drop_table(table)
