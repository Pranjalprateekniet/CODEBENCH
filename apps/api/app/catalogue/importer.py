"""Idempotent CLI seed importer for content/questions/*.json."""

import argparse
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.catalogue.schema import QuestionPayload, compute_content_hash, load_question_file
from app.db.models import (
    Question,
    QuestionSource,
    QuestionTopic,
    QuestionVersion,
    Topic,
    User,
)
from app.db.session import SessionLocal
from app.main import settings

_PARENTS = Path(__file__).resolve().parents
DEFAULT_QUESTIONS_DIR = (_PARENTS[4] if len(_PARENTS) > 4 else Path("/")) / "content" / "questions"


@dataclass
class ImportStats:
    questions_created: int = 0
    versions_created: int = 0
    topics_created: int = 0
    links_created: int = 0
    sources_created: int = 0
    dev_user_created: int = 0


def ensure_dev_user(db: Session, email: str, app_env: str) -> bool:
    """Create the seeded dev user only when APP_ENV=dev (per OD-3)."""
    if app_env != "dev":
        return False
    exists = db.scalar(select(User.id).where(User.email == email))
    if exists is not None:
        return False
    db.add(User(email=email, role="candidate"))
    db.flush()
    return True


def _upsert_source(db: Session, payload: QuestionPayload, stats: ImportStats) -> None:
    if payload.source_metadata is None:
        return
    meta = payload.source_metadata
    existing = db.scalar(
        select(QuestionSource).where(
            QuestionSource.name == meta.name,
            QuestionSource.url == meta.url,
        )
    )
    if existing is None:
        db.add(
            QuestionSource(
                name=meta.name,
                url=meta.url,
                licence=meta.licence,
                confidence=meta.confidence,
            )
        )
        db.flush()
        stats.sources_created += 1


def _upsert_topics(db: Session, question_id: int, names: list[str], stats: ImportStats) -> None:
    for name in names:
        topic = db.scalar(select(Topic).where(Topic.name == name))
        if topic is None:
            topic = Topic(name=name)
            db.add(topic)
            db.flush()
            stats.topics_created += 1
        link = db.get(QuestionTopic, (question_id, topic.id))
        if link is None:
            db.add(QuestionTopic(question_id=question_id, topic_id=topic.id))
            stats.links_created += 1


def import_question(db: Session, payload: QuestionPayload, stats: ImportStats) -> None:
    """Idempotently upsert one validated QuestionPayload into the catalogue."""
    question = db.scalar(select(Question).where(Question.slug == payload.slug))
    if question is None:
        question = Question(slug=payload.slug, status="published")
        db.add(question)
        db.flush()
        stats.questions_created += 1

    content_hash = compute_content_hash(payload)
    version = db.scalar(
        select(QuestionVersion).where(
            QuestionVersion.question_id == question.id,
            QuestionVersion.version == payload.version,
        )
    )
    if version is None:
        version = QuestionVersion(
            question_id=question.id,
            version=payload.version,
            kind="classic",
            title=payload.title,
            statement=payload.statement_md,
            difficulty=payload.difficulty,
            constraints=payload.constraints_md,
            examples=[ex.model_dump() for ex in payload.examples],
            signature=payload.signature,
            starter_code=payload.starter_code,
            limits=payload.limits,
            content_hash=content_hash,
        )
        db.add(version)
        db.flush()
        stats.versions_created += 1
    if question.current_version_id is None:
        question.current_version_id = version.id

    _upsert_topics(db, question.id, payload.topics, stats)
    _upsert_source(db, payload, stats)


def import_directory(
    db: Session,
    questions_dir: Path,
    dev_user_email: str | None = None,
    app_env: str = "dev",
) -> ImportStats:
    """Validate and idempotently import all JSON files in questions_dir."""
    stats = ImportStats()
    if dev_user_email and ensure_dev_user(db, dev_user_email, app_env):
        stats.dev_user_created = 1

    files = sorted(questions_dir.glob("*.json"))
    for path in files:
        payload = load_question_file(path)
        import_question(db, payload, stats)
    db.commit()
    return stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed CodeBench questions from JSON files.")
    parser.add_argument(
        "questions_dir",
        nargs="?",
        type=Path,
        default=DEFAULT_QUESTIONS_DIR,
        help="Directory containing question JSON files",
    )
    args = parser.parse_args()

    with SessionLocal() as db:
        stats = import_directory(
            db,
            args.questions_dir,
            dev_user_email=settings.dev_user_email,
            app_env=settings.app_env,
        )
    print(f"Import complete: {stats}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

