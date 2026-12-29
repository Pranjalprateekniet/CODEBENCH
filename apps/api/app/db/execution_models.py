"""Phase 2 execution tables: test_cases and reference_solutions."""

from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models import Base

JSON_VARIANT = JSON().with_variant(JSONB(), "postgresql")


class TestCase(Base):
    """Public or private test case tied to an immutable question_version."""

    __tablename__ = "test_cases"
    __table_args__ = (
        CheckConstraint("visibility IN ('public', 'private')", name="ck_test_cases_visibility"),
        UniqueConstraint("version_id", "visibility", "ordinal", name="uq_test_cases_ver_vis_ord"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    version_id: Mapped[int] = mapped_column(
        ForeignKey("question_versions.id", ondelete="CASCADE"), nullable=False
    )
    visibility: Mapped[str] = mapped_column(String(16), nullable=False)
    ordinal: Mapped[int] = mapped_column(Integer, nullable=False)
    input_json: Mapped[Any] = mapped_column(JSON_VARIANT, nullable=False)
    expected_json: Mapped[Any] = mapped_column(JSON_VARIANT, nullable=False)
    comparator: Mapped[str] = mapped_column(String(32), nullable=False, server_default="exact")
    category: Mapped[str | None] = mapped_column(String(64), nullable=True)


class ReferenceSolution(Base):
    """Validated reference solution for a question_version and language."""

    __tablename__ = "reference_solutions"
    __table_args__ = (
        CheckConstraint(
            "language IN ('java', 'python', 'cpp')",
            name="ck_reference_solutions_language",
        ),
        UniqueConstraint("version_id", "language", name="uq_reference_solutions_ver_lang"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    version_id: Mapped[int] = mapped_column(
        ForeignKey("question_versions.id", ondelete="CASCADE"), nullable=False
    )
    language: Mapped[str] = mapped_column(String(16), nullable=False)
    source: Mapped[str] = mapped_column(Text, nullable=False)
    validated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class CodeSnapshot(Base):
    """Immutable snapshot of candidate code captured on run or submit."""

    __tablename__ = "code_snapshots"
    __table_args__ = (
        CheckConstraint(
            "language IN ('java', 'python', 'cpp')",
            name="ck_code_snapshots_language",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    version_id: Mapped[int] = mapped_column(
        ForeignKey("question_versions.id", ondelete="CASCADE"), nullable=False
    )
    interview_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    language: Mapped[str] = mapped_column(String(16), nullable=False)
    source: Mapped[str] = mapped_column(Text, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    reason: Mapped[str] = mapped_column(String(32), nullable=False, server_default="submit")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class ExecutionResult(Base):
    """Recorded execution summary for a code_snapshot."""

    __tablename__ = "execution_results"
    __table_args__ = (
        CheckConstraint("mode IN ('run', 'submit')", name="ck_execution_results_mode"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    snapshot_id: Mapped[int] = mapped_column(
        ForeignKey("code_snapshots.id", ondelete="CASCADE"), nullable=False
    )
    mode: Mapped[str] = mapped_column(String(16), nullable=False)
    verdict: Mapped[str] = mapped_column(String(32), nullable=False)
    passed: Mapped[int] = mapped_column(Integer, nullable=False)
    total: Mapped[int] = mapped_column(Integer, nullable=False)
    time_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    memory_kb: Mapped[int | None] = mapped_column(Integer, nullable=True)
    judge0_token: Mapped[str | None] = mapped_column(String(64), nullable=True)
    stderr_sanitised: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

