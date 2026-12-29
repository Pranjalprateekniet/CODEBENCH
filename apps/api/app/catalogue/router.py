"""Read-only Phase 1 catalogue API endpoints."""

from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db.models import Question, QuestionTopic, QuestionVersion, Topic
from app.db.session import get_db

router = APIRouter(tags=["catalogue"])


class TopicItem(BaseModel):
    slug: str
    name: str


class QuestionSummary(BaseModel):
    id: int
    slug: str
    title: str
    difficulty: str
    topics: list[str]


class QuestionDetail(QuestionSummary):
    statement_md: str
    constraints_md: str
    examples: list[dict[str, Any]]
    starter_code: dict[str, str]
    signature: dict[str, Any]
    limits: dict[str, Any]


def _topics_by_question_id(db: Session, question_ids: list[int]) -> dict[int, list[str]]:
    if not question_ids:
        return {}
    rows = db.execute(
        select(QuestionTopic.question_id, Topic.name)
        .join(Topic, Topic.id == QuestionTopic.topic_id)
        .where(QuestionTopic.question_id.in_(question_ids))
        .order_by(Topic.name)
    ).all()
    grouped: dict[int, list[str]] = {qid: [] for qid in question_ids}
    for qid, name in rows:
        grouped[qid].append(name)
    return grouped


@router.get("/questions", response_model=list[QuestionSummary])
def list_questions(
    difficulty: Literal["easy", "medium", "hard"] | None = None,
    topic: str | None = None,
    q: str | None = Query(default=None, min_length=1),
    db: Session = Depends(get_db),
) -> list[QuestionSummary]:
    """List questions with optional difficulty, topic, and text search filters."""
    stmt = (
        select(Question.id, Question.slug, QuestionVersion.title, QuestionVersion.difficulty)
        .join(QuestionVersion, Question.current_version_id == QuestionVersion.id)
        .order_by(Question.id)
    )
    if difficulty is not None:
        stmt = stmt.where(QuestionVersion.difficulty == difficulty)
    if topic is not None:
        topic_qids = (
            select(QuestionTopic.question_id)
            .join(Topic, Topic.id == QuestionTopic.topic_id)
            .where(Topic.name == topic)
        )
        stmt = stmt.where(Question.id.in_(topic_qids))
    if q is not None:
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(Question.slug.ilike(pattern), QuestionVersion.title.ilike(pattern))
        )

    rows = db.execute(stmt).all()
    topics_map = _topics_by_question_id(db, [row.id for row in rows])
    return [
        QuestionSummary(
            id=row.id,
            slug=row.slug,
            title=row.title,
            difficulty=row.difficulty,
            topics=topics_map.get(row.id, []),
        )
        for row in rows
    ]


@router.get("/questions/{slug}", response_model=QuestionDetail)
def get_question(slug: str, db: Session = Depends(get_db)) -> QuestionDetail:
    """Return full detail for a question from its current_version."""
    row = db.execute(
        select(Question, QuestionVersion)
        .join(QuestionVersion, Question.current_version_id == QuestionVersion.id)
        .where(Question.slug == slug)
    ).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Question not found")

    question, version = row
    topics_map = _topics_by_question_id(db, [question.id])
    return QuestionDetail(
        id=question.id,
        slug=question.slug,
        title=version.title,
        difficulty=version.difficulty,
        topics=topics_map.get(question.id, []),
        statement_md=version.statement,
        constraints_md=version.constraints,
        examples=version.examples,
        starter_code=version.starter_code,
        signature=version.signature,
        limits=version.limits,
    )


@router.get("/topics", response_model=list[TopicItem])
def list_topics(db: Session = Depends(get_db)) -> list[TopicItem]:
    """Return all topics ordered alphabetically by name."""
    names = db.scalars(select(Topic.name).order_by(Topic.name)).all()
    return [TopicItem(slug=name, name=name) for name in names]

