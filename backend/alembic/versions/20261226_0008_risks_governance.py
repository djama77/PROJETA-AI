"""Add project risk register, RACI assignments and governance decisions.

Revision ID: 20261226_0008
Revises: 20261226_0007
"""
from alembic import op
import sqlalchemy as sa

revision = "20261226_0008"
down_revision = "20261226_0007"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "project_risk_register",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("code", sa.String(40), nullable=False),
        sa.Column("category", sa.String(50), nullable=False, server_default="other"),
        sa.Column("title", sa.String(300), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("causes", sa.Text()),
        sa.Column("consequences", sa.Text(), nullable=False),
        sa.Column("probability", sa.Integer(), nullable=False),
        sa.Column("impact", sa.Integer(), nullable=False),
        sa.Column("residual_probability", sa.Integer(), nullable=False),
        sa.Column("residual_impact", sa.Integer(), nullable=False),
        sa.Column("mitigation", sa.Text(), nullable=False),
        sa.Column("contingency", sa.Text()),
        sa.Column("owner", sa.String(200), nullable=False),
        sa.Column("review_date", sa.Date()),
        sa.Column("status", sa.String(30), nullable=False, server_default="open"),
        sa.Column("created_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("probability BETWEEN 1 AND 5", name="ck_risk_probability"),
        sa.CheckConstraint("impact BETWEEN 1 AND 5", name="ck_risk_impact"),
        sa.CheckConstraint("residual_probability BETWEEN 1 AND 5", name="ck_risk_residual_probability"),
        sa.CheckConstraint("residual_impact BETWEEN 1 AND 5", name="ck_risk_residual_impact"),
        sa.UniqueConstraint("project_id", "code", name="uq_project_risk_code"),
    )
    op.create_index("ix_project_risk_register_project_id", "project_risk_register", ["project_id"])

    op.create_table(
        "project_risk_reviews",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("risk_id", sa.Integer(), sa.ForeignKey("project_risk_register.id", ondelete="CASCADE"), nullable=False),
        sa.Column("previous_status", sa.String(30), nullable=False),
        sa.Column("new_status", sa.String(30), nullable=False),
        sa.Column("residual_probability", sa.Integer(), nullable=False),
        sa.Column("residual_impact", sa.Integer(), nullable=False),
        sa.Column("comment", sa.Text(), nullable=False),
        sa.Column("reviewed_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_risk_reviews_risk_id", "project_risk_reviews", ["risk_id"])

    op.create_table(
        "project_responsibility_assignments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("entity_type", sa.String(20), nullable=False),
        sa.Column("entity_id", sa.Integer(), nullable=False),
        sa.Column("responsibility_role", sa.String(1), nullable=False),
        sa.Column("responsible_party", sa.String(200), nullable=False),
        sa.Column("notes", sa.Text()),
        sa.Column("created_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("entity_type IN ('task','activity')", name="ck_raci_entity_type"),
        sa.CheckConstraint("responsibility_role IN ('R','A','C','I')", name="ck_raci_role"),
        sa.UniqueConstraint("project_id", "entity_type", "entity_id", "responsibility_role", "responsible_party", name="uq_project_raci_assignment"),
    )
    op.create_index("ix_project_responsibility_assignments_project_id", "project_responsibility_assignments", ["project_id"])

    op.create_table(
        "project_governance_decisions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("decision_date", sa.Date(), nullable=False),
        sa.Column("subject", sa.String(300), nullable=False),
        sa.Column("decision", sa.Text(), nullable=False),
        sa.Column("authority", sa.String(200), nullable=False),
        sa.Column("reference", sa.String(200)),
        sa.Column("status", sa.String(30), nullable=False, server_default="draft"),
        sa.Column("validation_comment", sa.Text()),
        sa.Column("created_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("validated_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("validated_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_governance_decisions_project_id", "project_governance_decisions", ["project_id"])


def downgrade():
    op.drop_index("ix_project_governance_decisions_project_id", table_name="project_governance_decisions")
    op.drop_table("project_governance_decisions")
    op.drop_index("ix_project_responsibility_assignments_project_id", table_name="project_responsibility_assignments")
    op.drop_table("project_responsibility_assignments")
    op.drop_index("ix_project_risk_reviews_risk_id", table_name="project_risk_reviews")
    op.drop_table("project_risk_reviews")
    op.drop_index("ix_project_risk_register_project_id", table_name="project_risk_register")
    op.drop_table("project_risk_register")
