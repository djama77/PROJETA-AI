"""Add WBS tasks and dependencies.

Revision ID: 20261226_0005
Revises: 20261226_0004
"""
from alembic import op
import sqlalchemy as sa

revision = "20261226_0005"
down_revision = "20261226_0004"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "project_tasks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("parent_task_id", sa.Integer(), sa.ForeignKey("project_tasks.id", ondelete="CASCADE")),
        sa.Column("code", sa.String(40)),
        sa.Column("title", sa.String(300), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("responsible", sa.String(200)),
        sa.Column("start_date", sa.String(10)),
        sa.Column("end_date", sa.String(10)),
        sa.Column("duration_days", sa.Integer()),
        sa.Column("progress", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("status", sa.String(30), nullable=False, server_default="planned"),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("project_id", "code", name="uq_project_task_code"),
    )
    op.create_index("ix_project_tasks_project_id", "project_tasks", ["project_id"])
    op.create_index("ix_project_tasks_parent_task_id", "project_tasks", ["parent_task_id"])

    op.create_table(
        "task_dependencies",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("predecessor_task_id", sa.Integer(), sa.ForeignKey("project_tasks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("successor_task_id", sa.Integer(), sa.ForeignKey("project_tasks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("dependency_type", sa.String(2), nullable=False, server_default="FS"),
        sa.Column("lag_days", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("predecessor_task_id", "successor_task_id", name="uq_task_dependency_pair"),
    )
    op.create_index("ix_task_dependencies_project_id", "task_dependencies", ["project_id"])
    op.create_index("ix_task_dependencies_predecessor_task_id", "task_dependencies", ["predecessor_task_id"])
    op.create_index("ix_task_dependencies_successor_task_id", "task_dependencies", ["successor_task_id"])


def downgrade():
    op.drop_index("ix_task_dependencies_successor_task_id", table_name="task_dependencies")
    op.drop_index("ix_task_dependencies_predecessor_task_id", table_name="task_dependencies")
    op.drop_index("ix_task_dependencies_project_id", table_name="task_dependencies")
    op.drop_table("task_dependencies")
    op.drop_index("ix_project_tasks_parent_task_id", table_name="project_tasks")
    op.drop_index("ix_project_tasks_project_id", table_name="project_tasks")
    op.drop_table("project_tasks")
