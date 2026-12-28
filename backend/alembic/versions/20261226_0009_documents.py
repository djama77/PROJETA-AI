"""Add secure project document library and extraction metadata.

Revision ID: 20261226_0009
Revises: 20261226_0008
"""
from alembic import op
import sqlalchemy as sa

revision = "20261226_0009"
down_revision = "20261226_0008"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "project_documents",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("organization_id", sa.Integer(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="SET NULL")),
        sa.Column("original_filename", sa.String(255), nullable=False),
        sa.Column("stored_filename", sa.String(100), nullable=False, unique=True),
        sa.Column("extension", sa.String(10), nullable=False),
        sa.Column("media_type", sa.String(150), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("category", sa.String(80), nullable=False, server_default="other"),
        sa.Column("description", sa.Text()),
        sa.Column("extraction_status", sa.String(30), nullable=False, server_default="pending"),
        sa.Column("extracted_text", sa.Text()),
        sa.Column("extraction_error", sa.Text()),
        sa.Column("uploaded_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_project_documents_organization_id", "project_documents", ["organization_id"])
    op.create_index("ix_project_documents_project_id", "project_documents", ["project_id"])
    op.create_index("ix_project_documents_sha256", "project_documents", ["sha256"])


def downgrade():
    op.drop_index("ix_project_documents_sha256", table_name="project_documents")
    op.drop_index("ix_project_documents_project_id", table_name="project_documents")
    op.drop_index("ix_project_documents_organization_id", table_name="project_documents")
    op.drop_table("project_documents")
