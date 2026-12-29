"""Phase 2 test_cases, reference_solutions, and public_test_cases view.

Revision ID: 0002_phase2_test_cases
Revises: 0001_phase1_catalogue
Create Date: 2026-12-29
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002_phase2_test_cases"
down_revision = "0001_phase1_catalogue"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "test_cases",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "version_id",
            sa.Integer(),
            sa.ForeignKey("question_versions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("visibility", sa.String(16), nullable=False),
        sa.Column("ordinal", sa.Integer(), nullable=False),
        sa.Column("input_json", postgresql.JSONB(), nullable=False),
        sa.Column("expected_json", postgresql.JSONB(), nullable=False),
        sa.Column("comparator", sa.String(32), nullable=False, server_default="exact"),
        sa.Column("category", sa.String(64), nullable=True),
        sa.CheckConstraint(
            "visibility IN ('public', 'private')",
            name="ck_test_cases_visibility",
        ),
        sa.UniqueConstraint(
            "version_id",
            "visibility",
            "ordinal",
            name="uq_test_cases_ver_vis_ord",
        ),
    )
    op.create_table(
        "reference_solutions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "version_id",
            sa.Integer(),
            sa.ForeignKey("question_versions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("language", sa.String(16), nullable=False),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("validated_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "language IN ('java', 'python', 'cpp')",
            name="ck_reference_solutions_language",
        ),
        sa.UniqueConstraint("version_id", "language", name="uq_reference_solutions_ver_lang"),
    )
    op.execute(
        """
        CREATE VIEW public_test_cases AS
        SELECT id, version_id, ordinal, input_json, expected_json, comparator, category
        FROM test_cases
        WHERE visibility = 'public'
        """
    )


def downgrade() -> None:
    op.execute("DROP VIEW IF EXISTS public_test_cases")
    op.drop_table("reference_solutions")
    op.drop_table("test_cases")

