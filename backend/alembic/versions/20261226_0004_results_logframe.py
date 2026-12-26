"""Add project results and logical framework entries.

Revision ID: 20261226_0004
Revises: 20261226_0003
"""
from alembic import op
import sqlalchemy as sa

revision = "20261226_0004"
down_revision = "20261226_0003"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "project_results",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("objective_id", sa.Integer(), sa.ForeignKey("project_objectives.id", ondelete="SET NULL")),
        sa.Column("level", sa.String(30), nullable=False, server_default="output"),
        sa.Column("title", sa.String(300), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("verification_notes", sa.Text()),
        sa.Column("status", sa.String(30), nullable=False, server_default="draft"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_results_project_id", "project_results", ["project_id"])
    op.create_index("ix_project_results_objective_id", "project_results", ["objective_id"])

    op.create_table(
        "logframe_entries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("objective_id", sa.Integer(), sa.ForeignKey("project_objectives.id", ondelete="SET NULL")),
        sa.Column("result_id", sa.Integer(), sa.ForeignKey("project_results.id", ondelete="SET NULL")),
        sa.Column("level", sa.String(30), nullable=False),
        sa.Column("narrative", sa.Text(), nullable=False),
        sa.Column("indicators", sa.Text()),
        sa.Column("means_of_verification", sa.Text()),
        sa.Column("assumptions", sa.Text()),
        sa.Column("risks", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_logframe_entries_project_id", "logframe_entries", ["project_id"])
    op.create_index("ix_logframe_entries_objective_id", "logframe_entries", ["objective_id"])
    op.create_index("ix_logframe_entries_result_id", "logframe_entries", ["result_id"])


def downgrade():
    op.drop_index("ix_logframe_entries_result_id", table_name="logframe_entries")
    op.drop_index("ix_logframe_entries_objective_id", table_name="logframe_entries")
    op.drop_index("ix_logframe_entries_project_id", table_name="logframe_entries")
    op.drop_table("logframe_entries")
    op.drop_index("ix_project_results_objective_id", table_name="project_results")
    op.drop_index("ix_project_results_project_id", table_name="project_results")
    op.drop_table("project_results")
