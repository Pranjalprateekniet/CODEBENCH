"""Phase 2 code_snapshots and execution_results tables.

Revision ID: 0003_phase2_execution_results
Revises: 0002_phase2_test_cases
Create Date: 2026-12-29
"""

import sqlalchemy as sa
from alembic import op

revision = "0003_phase2_execution_results"
down_revision = "0002_phase2_test_cases"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "code_snapshots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "version_id",
            sa.Integer(),
            sa.ForeignKey("question_versions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("interview_id", sa.Integer(), nullable=True),
        sa.Column("language", sa.String(16), nullable=False),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("reason", sa.String(32), nullable=False, server_default="submit"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint(
            "language IN ('java', 'python', 'cpp')",
            name="ck_code_snapshots_language",
        ),
    )
    op.create_table(
        "execution_results",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "snapshot_id",
            sa.Integer(),
            sa.ForeignKey("code_snapshots.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("mode", sa.String(16), nullable=False),
        sa.Column("verdict", sa.String(32), nullable=False),
        sa.Column("passed", sa.Integer(), nullable=False),
        sa.Column("total", sa.Integer(), nullable=False),
        sa.Column("time_ms", sa.Integer(), nullable=True),
        sa.Column("memory_kb", sa.Integer(), nullable=True),
        sa.Column("judge0_token", sa.String(64), nullable=True),
        sa.Column("stderr_sanitised", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint("mode IN ('run', 'submit')", name="ck_execution_results_mode"),
    )


def downgrade() -> None:
    op.drop_table("execution_results")
    op.drop_table("code_snapshots")

