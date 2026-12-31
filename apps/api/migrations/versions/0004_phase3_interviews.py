"""Phase 3 company_profiles, interviews, and interview_turns tables.

Revision ID: 0004_phase3_interviews
Revises: 0003_phase2_execution_results
Create Date: 2026-12-31
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0004_phase3_interviews"
down_revision = "0003_phase2_execution_results"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "company_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company_slug", sa.String(120), nullable=False),
        sa.Column("role_slug", sa.String(120), nullable=False),
        sa.Column("topic_weights", postgresql.JSONB(), nullable=False),
        sa.Column("difficulty_mix", postgresql.JSONB(), nullable=False),
        sa.Column("rubric_emphasis", postgresql.JSONB(), nullable=False),
        sa.Column("ambiguity_level", sa.String(32), nullable=False, server_default="medium"),
        sa.Column("confidence_score", sa.Float(), nullable=False, server_default="0.5"),
        sa.Column("source_provenance", sa.String(255), nullable=False),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint("company_slug", "role_slug", name="uq_company_profiles_company_role"),
        sa.CheckConstraint(
            "confidence_score >= 0.0 AND confidence_score <= 1.0",
            name="ck_company_profiles_confidence",
        ),
    )
    op.create_table(
        "interviews",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column(
            "question_version_id",
            sa.Integer(),
            sa.ForeignKey("question_versions.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("company_slug", sa.String(120), nullable=False),
        sa.Column("role_slug", sa.String(120), nullable=False),
        sa.Column("difficulty", sa.String(16), nullable=False),
        sa.Column("target_topic", sa.String(64), nullable=True),
        sa.Column("phase", sa.String(32), nullable=False, server_default="clarify"),
        sa.Column("status", sa.String(32), nullable=False, server_default="active"),
        sa.Column("state_json", postgresql.JSONB(), nullable=False),
        sa.Column("hint_level", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint(
            "phase IN ('clarify', 'approach', 'code', 'complexity', 'twist', 'completed')",
            name="ck_interviews_phase",
        ),
        sa.CheckConstraint(
            "status IN ('active', 'completed', 'abandoned')", name="ck_interviews_status"
        ),
        sa.CheckConstraint("hint_level >= 0", name="ck_interviews_hint_level"),
    )
    op.create_table(
        "interview_turns",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "interview_id",
            sa.Integer(),
            sa.ForeignKey("interviews.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("turn_index", sa.Integer(), nullable=False),
        sa.Column("speaker", sa.String(32), nullable=False),
        sa.Column("phase", sa.String(32), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("model_used", sa.String(120), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint("interview_id", "turn_index", name="uq_interview_turns_int_idx"),
        sa.CheckConstraint(
            "speaker IN ('interviewer', 'candidate', 'system')", name="ck_interview_turns_speaker"
        ),
        sa.CheckConstraint("turn_index >= 0", name="ck_interview_turns_index"),
    )


def downgrade() -> None:
    op.drop_table("interview_turns")
    op.drop_table("interviews")
    op.drop_table("company_profiles")
