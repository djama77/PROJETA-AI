"""Add organization tenancy and security identity tables.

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

def upgrade():
    # Create newly introduced tables for a clean installation. Existing tables
    # are left untouched by create_all and receive additive changes below.
    from app.database import Base
    from app import models, domain_models
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind, checkfirst=True)

    columns = {c["name"] for c in inspect(bind).get_columns("projects")}
    if "organization_id" not in columns:
        with op.batch_alter_table("projects") as batch:
            batch.add_column(sa.Column("organization_id", sa.Integer(), nullable=True))
            batch.create_foreign_key("fk_projects_organization_id", "organizations", ["organization_id"], ["id"], ondelete="RESTRICT")
        op.create_index("ix_projects_organization_id", "projects", ["organization_id"])
        result = bind.execute(text("SELECT id FROM organizations WHERE name = :name"), {"name": "Organisation historique PROJETA AI"}).first()
        if result is None:
            bind.execute(text("INSERT INTO organizations (name, created_at) VALUES (:name, CURRENT_TIMESTAMP)"), {"name": "Organisation historique PROJETA AI"})
            org_id = bind.execute(text("SELECT id FROM organizations WHERE name = :name"), {"name": "Organisation historique PROJETA AI"}).scalar_one()
        else:
            org_id = result[0]
        bind.execute(text("UPDATE projects SET organization_id = :org_id WHERE organization_id IS NULL"), {"org_id": org_id})
        with op.batch_alter_table("projects") as batch:
            batch.alter_column("organization_id", existing_type=sa.Integer(), nullable=False)

    columns = {c["name"] for c in inspect(bind).get_columns("projects")}
    if "created_by_user_id" not in columns:
        with op.batch_alter_table("projects") as batch:
            batch.add_column(sa.Column("created_by_user_id", sa.Integer(), nullable=True))
            batch.create_foreign_key("fk_projects_created_by_user_id", "users", ["created_by_user_id"], ["id"], ondelete="RESTRICT")
        op.create_index("ix_projects_created_by_user_id", "projects", ["created_by_user_id"])

def downgrade():
    bind = op.get_bind()
    columns = {c["name"] for c in inspect(bind).get_columns("projects")}
    if "created_by_user_id" in columns:
        op.drop_index("ix_projects_created_by_user_id", table_name="projects")
        with op.batch_alter_table("projects") as batch:
            batch.drop_constraint("fk_projects_created_by_user_id", type_="foreignkey")
            batch.drop_column("created_by_user_id")
    if "organization_id" in columns:
        op.drop_index("ix_projects_organization_id", table_name="projects")
        with op.batch_alter_table("projects") as batch:
            batch.drop_constraint("fk_projects_organization_id", type_="foreignkey")
            batch.drop_column("organization_id")
