"""Add project monitoring indicators and verified observations.

Revision ID: 20261226_0007
Revises: 20261226_0006
"""
from alembic import op
import sqlalchemy as sa

revision = "20261226_0007"
down_revision = "20261226_0006"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "project_monitoring_indicators",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("result_id", sa.Integer(), sa.ForeignKey("project_results.id", ondelete="SET NULL")),
        sa.Column("logframe_entry_id", sa.Integer(), sa.ForeignKey("logframe_entries.id", ondelete="SET NULL")),
        sa.Column("code", sa.String(80), nullable=False),
        sa.Column("name", sa.String(300), nullable=False),
        sa.Column("definition", sa.Text(), nullable=False),
        sa.Column("unit", sa.String(80), nullable=False),
        sa.Column("baseline", sa.Numeric(18, 4)),
        sa.Column("target", sa.Numeric(18, 4), nullable=False),
        sa.Column("direction", sa.String(20), nullable=False, server_default="increase"),
        sa.Column("frequency", sa.String(40), nullable=False, server_default="quarterly"),
        sa.Column("verification_source", sa.Text(), nullable=False),
        sa.Column("disaggregation", sa.Text()),
        sa.Column("status", sa.String(30), nullable=False, server_default="draft"),
        sa.Column("created_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("validated_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("validated_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("project_id", "code", name="uq_monitoring_indicator_project_code"),
    )
    op.create_index("ix_project_monitoring_indicators_project_id", "project_monitoring_indicators", ["project_id"])
    op.create_index("ix_project_monitoring_indicators_result_id", "project_monitoring_indicators", ["result_id"])
    op.create_index("ix_project_monitoring_indicators_logframe_entry_id", "project_monitoring_indicators", ["logframe_entry_id"])

    op.create_table(
        "project_indicator_observations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("indicator_id", sa.Integer(), sa.ForeignKey("project_monitoring_indicators.id", ondelete="CASCADE"), nullable=False),
        sa.Column("period_start", sa.Date(), nullable=False),
        sa.Column("period_end", sa.Date(), nullable=False),
        sa.Column("value", sa.Numeric(18, 4), nullable=False),
        sa.Column("disaggregation_values", sa.Text()),
        sa.Column("source_reference", sa.Text(), nullable=False),
        sa.Column("comment", sa.Text()),
        sa.Column("verification_status", sa.String(30), nullable=False, server_default="unverified"),
        sa.Column("entered_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("reviewed_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("reviewed_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("indicator_id", "period_end", name="uq_indicator_observation_period"),
    )
    op.create_index("ix_project_indicator_observations_indicator_id", "project_indicator_observations", ["indicator_id"])


def downgrade():
    op.drop_index("ix_project_indicator_observations_indicator_id", table_name="project_indicator_observations")
    op.drop_table("project_indicator_observations")
    op.drop_index("ix_project_monitoring_indicators_logframe_entry_id", table_name="project_monitoring_indicators")
    op.drop_index("ix_project_monitoring_indicators_result_id", table_name="project_monitoring_indicators")
    op.drop_index("ix_project_monitoring_indicators_project_id", table_name="project_monitoring_indicators")
    op.drop_table("project_monitoring_indicators")
