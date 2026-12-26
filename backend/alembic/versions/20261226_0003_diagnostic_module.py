"""Add structured project diagnostic, stakeholders and needs.

Revision ID: 20261226_0003
Revises: 20261225_0002
"""
from alembic import op
import sqlalchemy as sa

revision = "20261226_0003"
down_revision = "20261225_0002"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "project_diagnostic_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("category", sa.String(30), nullable=False),
        sa.Column("title", sa.String(250), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("evidence", sa.Text()),
        sa.Column("source_document", sa.String(500)),
        sa.Column("source_locator", sa.String(120)),
        sa.Column("verification_status", sa.String(30), nullable=False, server_default="to_verify"),
        sa.Column("created_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_diagnostic_items_project_id", "project_diagnostic_items", ["project_id"])
    op.create_index("ix_project_diagnostic_items_category", "project_diagnostic_items", ["category"])
    op.create_table(
        "project_stakeholders",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("stakeholder_type", sa.String(80), nullable=False, server_default="institution"),
        sa.Column("interest", sa.Text()),
        sa.Column("influence", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("expectations", sa.Text()),
        sa.Column("contribution", sa.Text()),
        sa.Column("position", sa.String(30), nullable=False, server_default="neutral"),
        sa.Column("created_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_stakeholders_project_id", "project_stakeholders", ["project_id"])
    op.create_table(
        "project_needs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("target_group", sa.String(200), nullable=False),
        sa.Column("need", sa.String(300), nullable=False),
        sa.Column("justification", sa.Text()),
        sa.Column("priority", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("evidence", sa.Text()),
        sa.Column("source_document", sa.String(500)),
        sa.Column("source_locator", sa.String(120)),
        sa.Column("verification_status", sa.String(30), nullable=False, server_default="to_verify"),
        sa.Column("created_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_needs_project_id", "project_needs", ["project_id"])

def downgrade():
    op.drop_table("project_needs")
    op.drop_table("project_stakeholders")
    op.drop_table("project_diagnostic_items")
