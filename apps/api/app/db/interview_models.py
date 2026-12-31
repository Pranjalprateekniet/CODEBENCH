"""Phase 3 interview ORM models: company_profiles, interviews, and interview_turns."""

from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.execution_models import JSON_VARIANT
from app.db.models import Base


class CompanyProfile(Base):
    """Cached company/role interview weighting and rubric emphasis profile."""

    __tablename__ = "company_profiles"
    __table_args__ = (
        UniqueConstraint("company_slug", "role_slug", name="uq_company_profiles_company_role"),
        CheckConstraint(
            "confidence_score >= 0.0 AND confidence_score <= 1.0",
            name="ck_company_profiles_confidence",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_slug: Mapped[str] = mapped_column(String(120), nullable=False)
    role_slug: Mapped[str] = mapped_column(String(120), nullable=False)
    topic_weights: Mapped[dict[str, float]] = mapped_column(JSON_VARIANT, nullable=False)
    difficulty_mix: Mapped[dict[str, float]] = mapped_column(JSON_VARIANT, nullable=False)
    rubric_emphasis: Mapped[dict[str, float]] = mapped_column(JSON_VARIANT, nullable=False)
    ambiguity_level: Mapped[str] = mapped_column(
        String(32), nullable=False, server_default="medium"
    )
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False, server_default="0.5")
    source_provenance: Mapped[str] = mapped_column(String(255), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Interview(Base):
    """Persistent Phase 3 mock interview session state and phase tracking."""

    __tablename__ = "interviews"
    __table_args__ = (
        CheckConstraint(
            "phase IN ('clarify', 'approach', 'code', 'complexity', 'twist', 'completed')",
            name="ck_interviews_phase",
        ),
        CheckConstraint(
            "status IN ('active', 'completed', 'abandoned')",
            name="ck_interviews_status",
        ),
        CheckConstraint("hint_level >= 0", name="ck_interviews_hint_level"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    question_version_id: Mapped[int] = mapped_column(
        ForeignKey("question_versions.id", ondelete="RESTRICT"), nullable=False
    )
    company_slug: Mapped[str] = mapped_column(String(120), nullable=False)
    role_slug: Mapped[str] = mapped_column(String(120), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(16), nullable=False)
    target_topic: Mapped[str | None] = mapped_column(String(64), nullable=True)
    phase: Mapped[str] = mapped_column(String(32), nullable=False, server_default="clarify")
    status: Mapped[str] = mapped_column(String(32), nullable=False, server_default="active")
    state_json: Mapped[dict[str, Any]] = mapped_column(JSON_VARIANT, nullable=False)
    hint_level: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class InterviewTurn(Base):
    """Ordered dialogue turn within an interview session."""

    __tablename__ = "interview_turns"
    __table_args__ = (
        UniqueConstraint("interview_id", "turn_index", name="uq_interview_turns_int_idx"),
        CheckConstraint(
            "speaker IN ('interviewer', 'candidate', 'system')",
            name="ck_interview_turns_speaker",
        ),
        CheckConstraint("turn_index >= 0", name="ck_interview_turns_index"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    interview_id: Mapped[int] = mapped_column(
        ForeignKey("interviews.id", ondelete="CASCADE"), nullable=False
    )
    turn_index: Mapped[int] = mapped_column(Integer, nullable=False)
    speaker: Mapped[str] = mapped_column(String(32), nullable=False)
    phase: Mapped[str] = mapped_column(String(32), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    model_used: Mapped[str | None] = mapped_column(String(120), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

