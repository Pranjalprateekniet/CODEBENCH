"""Dedicated access layer for test cases and reference solutions.

Only execution and validation code may import this module. Public catalogue
and interview LLM modules must never import it or read private rows.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.execution_models import ReferenceSolution, TestCase


def get_public_test_cases(db: Session, version_id: int) -> list[TestCase]:
    """Return ordered public sample cases for a question_version."""
    return list(
        db.scalars(
            select(TestCase)
            .where(TestCase.version_id == version_id, TestCase.visibility == "public")
            .order_by(TestCase.ordinal)
        ).all()
    )


def get_private_test_cases(db: Session, version_id: int) -> list[TestCase]:
    """Return ordered private cases for a question_version."""
    return list(
        db.scalars(
            select(TestCase)
            .where(TestCase.version_id == version_id, TestCase.visibility == "private")
            .order_by(TestCase.ordinal)
        ).all()
    )


def get_all_test_cases(db: Session, version_id: int) -> list[TestCase]:
    """Return all public + private cases for full submission evaluation."""
    return list(
        db.scalars(
            select(TestCase)
            .where(TestCase.version_id == version_id)
            .order_by(TestCase.visibility.desc(), TestCase.ordinal)
        ).all()
    )


def get_reference_solution(
    db: Session, version_id: int, language: str
) -> ReferenceSolution | None:
    """Return the reference solution for a version and language, if present."""
    return db.scalar(
        select(ReferenceSolution).where(
            ReferenceSolution.version_id == version_id,
            ReferenceSolution.language == language,
        )
    )

