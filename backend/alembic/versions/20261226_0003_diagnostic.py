"""Add project diagnostic, needs and stakeholder records.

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
        "project_diagnostics",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("context_summary", sa.Text()),
        sa.Column("territorial_context", sa.Text()),
        sa.Column("institutional_context", sa.Text()),
        sa.Column("problem_statement", sa.Text()),
        sa.Column("problem_causes", sa.Text()),
        sa.Column("problem_effects", sa.Text()),
        sa.Column("target_groups", sa.Text()),
        sa.Column("opportunities", sa.Text()),
        sa.Column("constraints", sa.Text()),
        sa.Column("strengths", sa.Text()),
        sa.Column("weaknesses", sa.Text()),
        sa.Column("swot_opportunities", sa.Text()),
        sa.Column("threats", sa.Text()),
        sa.Column("evidence_notes", sa.Text()),
        sa.Column("status", sa.String(30), nullable=False, server_default="draft"),
        sa.Column("validated_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("validated_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_diagnostics_project_id", "project_diagnostics", ["project_id"], unique=True)

    op.create_table(
        "project_stakeholders",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("category", sa.String(100)),
        sa.Column("interest_level", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("influence_level", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("position", sa.String(30), nullable=False, server_default="unknown"),
        sa.Column("expectations", sa.Text()),
        sa.Column("contribution", sa.Text()),
        sa.Column("engagement_strategy", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_stakeholders_project_id", "project_stakeholders", ["project_id"])

    op.create_table(
        "project_needs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(250), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("target_group", sa.String(200)),
        sa.Column("priority", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("evidence", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_needs_project_id", "project_needs", ["project_id"])


def downgrade():
    op.drop_index("ix_project_needs_project_id", table_name="project_needs")
    op.drop_table("project_needs")
    op.drop_index("ix_project_stakeholders_project_id", table_name="project_stakeholders")
    op.drop_table("project_stakeholders")
    op.drop_index("ix_project_diagnostics_project_id", table_name="project_diagnostics")
    op.drop_table("project_diagnostics")
