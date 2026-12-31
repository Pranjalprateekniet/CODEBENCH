"""Dynamic company/role profile resolution and fallback-cascade question selector."""

from dataclasses import dataclass
from typing import Literal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.interview_models import CompanyProfile
from app.db.models import Question, QuestionTopic, QuestionVersion, Topic

MatchReason = Literal["exact", "relaxed_topic", "relaxed_difficulty", "fallback", "explicit"]

_DEFAULT_TOPICS: dict[str, float] = {
    "arrays": 0.35,
    "hashing": 0.25,
    "trees": 0.20,
    "dynamic-programming": 0.20,
}
_DEFAULT_DIFFICULTY_MIX: dict[str, float] = {"easy": 0.25, "medium": 0.55, "hard": 0.20}
_DEFAULT_RUBRIC: dict[str, float] = {
    "problem_understanding": 0.2,
    "approach": 0.3,
    "correctness": 0.3,
    "complexity": 0.2,
}


@dataclass(frozen=True)
class ProfileMatch:
    """Resolved company/role profile or blended role baseline."""

    company_slug: str
    role_slug: str
    topic_weights: dict[str, float]
    difficulty_mix: dict[str, float]
    rubric_emphasis: dict[str, float]
    ambiguity_level: str
    confidence_score: float
    source_provenance: str
    is_fallback: bool


@dataclass(frozen=True)
class QuestionSelection:
    """Selected verified question version and cascade match reason."""

    question: Question
    version: QuestionVersion
    match_reason: MatchReason


def _blend_dicts(items: list[dict[str, float]], default: dict[str, float]) -> dict[str, float]:
    if not items:
        return dict(default)
    totals: dict[str, float] = {}
    for mapping in items:
        for key, val in mapping.items():
            totals[key] = totals.get(key, 0.0) + float(val)
    count = float(len(items))
    return {k: round(v / count, 4) for k, v in totals.items()}


def resolve_company_profile(
    db: Session,
    company_slug: str,
    role_slug: str,
) -> ProfileMatch:
    """Resolve exact CompanyProfile or return a blended role baseline."""
    exact = db.scalar(
        select(CompanyProfile).where(
            CompanyProfile.company_slug == company_slug,
            CompanyProfile.role_slug == role_slug,
        )
    )
    if exact is not None:
        return ProfileMatch(
            company_slug=exact.company_slug,
            role_slug=exact.role_slug,
            topic_weights=dict(exact.topic_weights),
            difficulty_mix=dict(exact.difficulty_mix),
            rubric_emphasis=dict(exact.rubric_emphasis),
            ambiguity_level=exact.ambiguity_level,
            confidence_score=float(exact.confidence_score),
            source_provenance=exact.source_provenance,
            is_fallback=False,
        )

    role_peers = db.scalars(
        select(CompanyProfile).where(CompanyProfile.role_slug == role_slug)
    ).all()
    if role_peers:
        avg_conf = sum(float(p.confidence_score) for p in role_peers) / len(role_peers)
        return ProfileMatch(
            company_slug=company_slug,
            role_slug=role_slug,
            topic_weights=_blend_dicts([p.topic_weights for p in role_peers], _DEFAULT_TOPICS),
            difficulty_mix=_blend_dicts(
                [p.difficulty_mix for p in role_peers], _DEFAULT_DIFFICULTY_MIX
            ),
            rubric_emphasis=_blend_dicts(
                [p.rubric_emphasis for p in role_peers], _DEFAULT_RUBRIC
            ),
            ambiguity_level="medium",
            confidence_score=round(min(0.45, avg_conf * 0.6), 3),
            source_provenance="blended_role_baseline",
            is_fallback=True,
        )

    return ProfileMatch(
        company_slug=company_slug,
        role_slug=role_slug,
        topic_weights=dict(_DEFAULT_TOPICS),
        difficulty_mix=dict(_DEFAULT_DIFFICULTY_MIX),
        rubric_emphasis=dict(_DEFAULT_RUBRIC),
        ambiguity_level="medium",
        confidence_score=0.25,
        source_provenance="default_role_baseline",
        is_fallback=True,
    )


def select_question(
    db: Session,
    *,
    difficulty: str,
    target_topic: str | None = None,
    question_slug: str | None = None,
) -> QuestionSelection:
    """Select a verified question using a graceful 4-tier fallback cascade."""
    base = (
        select(Question, QuestionVersion)
        .join(QuestionVersion, Question.current_version_id == QuestionVersion.id)
        .order_by(Question.id)
    )

    if question_slug is not None:
        row = db.execute(base.where(Question.slug == question_slug)).first()
        if row is None:
            raise LookupError(f"Question '{question_slug}' not found")
        return QuestionSelection(question=row[0], version=row[1], match_reason="explicit")

    topic_qids = (
        select(QuestionTopic.question_id)
        .join(Topic, Topic.id == QuestionTopic.topic_id)
        .where(Topic.name == target_topic)
        if target_topic
        else None
    )

    candidates: list[tuple[MatchReason, object]] = []
    if topic_qids is not None:
        exact_stmt = base.where(
            QuestionVersion.difficulty == difficulty, Question.id.in_(topic_qids)
        )
        candidates.append(("exact", exact_stmt))
        candidates.append(("relaxed_topic", base.where(QuestionVersion.difficulty == difficulty)))
        candidates.append(("relaxed_difficulty", base.where(Question.id.in_(topic_qids))))
    else:
        candidates.append(("exact", base.where(QuestionVersion.difficulty == difficulty)))
    candidates.append(("fallback", base))

    for reason, stmt in candidates:
        row = db.execute(stmt).first()
        if row is not None:
            return QuestionSelection(question=row[0], version=row[1], match_reason=reason)

    raise LookupError("No verified questions available")
