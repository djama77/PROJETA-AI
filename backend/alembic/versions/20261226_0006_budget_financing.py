"""Add precise project budget, financing sources and expenditure review.

Revision ID: 20261226_0006
Revises: 20261226_0005
"""
from alembic import op
import sqlalchemy as sa

revision = "20261226_0006"
down_revision = "20261226_0005"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "project_budget_lines",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("activity_id", sa.Integer(), sa.ForeignKey("project_activities.id", ondelete="SET NULL")),
        sa.Column("code", sa.String(50)),
        sa.Column("category", sa.String(80), nullable=False, server_default="other"),
        sa.Column("label", sa.String(300), nullable=False),
        sa.Column("quantity", sa.Numeric(18, 3), nullable=False, server_default="1"),
        sa.Column("unit", sa.String(40), nullable=False, server_default="unité"),
        sa.Column("unit_cost", sa.Numeric(18, 2), nullable=False, server_default="0"),
        sa.Column("currency", sa.String(3), nullable=False, server_default="DJF"),
        sa.Column("period", sa.String(20)),
        sa.Column("funding_source", sa.String(200)),
        sa.Column("assumption", sa.Text()),
        sa.Column("justification", sa.Text()),
        sa.Column("status", sa.String(30), nullable=False, server_default="draft"),
        sa.Column("validated_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("validated_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_budget_lines_project_id", "project_budget_lines", ["project_id"])
    op.create_index("ix_project_budget_lines_activity_id", "project_budget_lines", ["activity_id"])

    op.create_table(
        "project_funding_sources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("source_type", sa.String(50), nullable=False, server_default="public"),
        sa.Column("currency", sa.String(3), nullable=False, server_default="DJF"),
        sa.Column("expected_amount", sa.Numeric(18, 2), nullable=False, server_default="0"),
        sa.Column("secured_amount", sa.Numeric(18, 2), nullable=False, server_default="0"),
        sa.Column("status", sa.String(30), nullable=False, server_default="expected"),
        sa.Column("reference", sa.String(200)),
        sa.Column("notes", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_funding_sources_project_id", "project_funding_sources", ["project_id"])

    op.create_table(
        "project_expenditures",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("budget_line_id", sa.Integer(), sa.ForeignKey("project_budget_lines.id", ondelete="SET NULL")),
        sa.Column("funding_source_id", sa.Integer(), sa.ForeignKey("project_funding_sources.id", ondelete="SET NULL")),
        sa.Column("reference", sa.String(100), nullable=False),
        sa.Column("label", sa.String(300), nullable=False),
        sa.Column("expenditure_date", sa.String(10), nullable=False),
        sa.Column("amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False, server_default="DJF"),
        sa.Column("evidence_reference", sa.Text()),
        sa.Column("verification_status", sa.String(30), nullable=False, server_default="unverified"),
        sa.Column("created_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("verified_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("verified_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_expenditures_project_id", "project_expenditures", ["project_id"])
    op.create_index("ix_project_expenditures_budget_line_id", "project_expenditures", ["budget_line_id"])
    op.create_index("ix_project_expenditures_funding_source_id", "project_expenditures", ["funding_source_id"])


def downgrade():
    op.drop_index("ix_project_expenditures_funding_source_id", table_name="project_expenditures")
    op.drop_index("ix_project_expenditures_budget_line_id", table_name="project_expenditures")
    op.drop_index("ix_project_expenditures_project_id", table_name="project_expenditures")
    op.drop_table("project_expenditures")
    op.drop_index("ix_project_funding_sources_project_id", table_name="project_funding_sources")
    op.drop_table("project_funding_sources")
    op.drop_index("ix_project_budget_lines_activity_id", table_name="project_budget_lines")
    op.drop_index("ix_project_budget_lines_project_id", table_name="project_budget_lines")
    op.drop_table("project_budget_lines")
