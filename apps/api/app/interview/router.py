"""Phase 3 REST interview session and turn endpoints."""

from datetime import datetime
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.catalogue.drafts import get_current_user
from app.db.interview_models import Interview, InterviewTurn
from app.db.models import Question, QuestionVersion, User
from app.db.session import get_db
from app.interview.graph import generate_opening_turn, run_interview_turn
from app.interview.llm_client import GroqClient, LLMRateLimitError, LLMUnavailableError
from app.interview.redaction import SafeQuestionContext, SafeTurn
from app.interview.selector import resolve_company_profile, select_question

router = APIRouter(prefix="/interviews", tags=["interviews"])


def get_llm_client() -> GroqClient:
    """FastAPI dependency returning the GroqClient (overridable in tests)."""
    return GroqClient()


class CreateInterviewRequest(BaseModel):
    company_slug: str = Field(min_length=1, max_length=120)
    role_slug: str = Field(min_length=1, max_length=120)
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    target_topic: str | None = Field(default=None, max_length=64)
    question_slug: str | None = Field(default=None, max_length=160)


class TurnOut(BaseModel):
    turn_index: int
    speaker: str
    phase: str
    content: str
    model_used: str | None = None
    created_at: datetime


class InterviewOut(BaseModel):
    id: int
    question_slug: str
    question_title: str
    company_slug: str
    role_slug: str
    difficulty: str
    target_topic: str | None
    phase: str
    status: str
    hint_level: int
    match_reason: str
    profile_match: dict[str, Any]
    turns: list[TurnOut]


class PostTurnRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    language: Literal["java", "python", "cpp"] = "python"
    candidate_code: str = ""
    latest_verdict: str | None = Field(default=None, max_length=64)


class PostTurnResponse(BaseModel):
    interview_id: int
    phase: str
    status: str
    hint_level: int
    candidate_turn: TurnOut
    interviewer_turn: TurnOut


def _safe_q(q: Question, v: QuestionVersion) -> SafeQuestionContext:
    return SafeQuestionContext(
        slug=q.slug, title=v.title, difficulty=v.difficulty,
        statement_md=v.statement, constraints_md=v.constraints, examples=list(v.examples),
    )


def _turn_out(t: InterviewTurn) -> TurnOut:
    return TurnOut(
        turn_index=t.turn_index, speaker=t.speaker, phase=t.phase,
        content=t.content, model_used=t.model_used, created_at=t.created_at,
    )


def _get_owned(db: Session, interview_id: int, user_id: int) -> Interview:
    iv = db.scalar(
        select(Interview).where(Interview.id == interview_id, Interview.user_id == user_id)
    )
    if iv is None:
        raise HTTPException(status_code=404, detail="Interview not found")
    return iv


def _load_qv(db: Session, version_id: int) -> tuple[Question, QuestionVersion]:
    return db.execute(
        select(Question, QuestionVersion)
        .join(QuestionVersion, QuestionVersion.question_id == Question.id)
        .where(QuestionVersion.id == version_id)
    ).one()


def _interview_out(
    iv: Interview, q: Question, v: QuestionVersion, turns: list[InterviewTurn]
) -> InterviewOut:
    state = dict(iv.state_json or {})
    return InterviewOut(
        id=iv.id, question_slug=q.slug, question_title=v.title,
        company_slug=iv.company_slug, role_slug=iv.role_slug,
        difficulty=iv.difficulty, target_topic=iv.target_topic,
        phase=iv.phase, status=iv.status, hint_level=iv.hint_level,
        match_reason=str(state.get("match_reason", "exact")),
        profile_match=dict(state.get("profile_match") or {}),
        turns=[_turn_out(t) for t in turns],
    )


@router.post("", response_model=InterviewOut, status_code=201)
async def create_interview(
    body: CreateInterviewRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    client: GroqClient = Depends(get_llm_client),
) -> InterviewOut:
    """Create an interview session and generate the opening story-framed turn."""
    profile = resolve_company_profile(db, body.company_slug, body.role_slug)
    try:
        sel = select_question(
            db, difficulty=body.difficulty, target_topic=body.target_topic,
            question_slug=body.question_slug,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        reply, model_used = await generate_opening_turn(
            client, question=_safe_q(sel.question, sel.version),
            company_slug=profile.company_slug, role_slug=profile.role_slug,
            ambiguity_level=profile.ambiguity_level,
        )
    except LLMRateLimitError as exc:
        raise HTTPException(status_code=429, detail="LLM rate limit exceeded") from exc
    except LLMUnavailableError as exc:
        raise HTTPException(status_code=503, detail="LLM service unavailable") from exc

    profile_info = {
        "confidence_score": profile.confidence_score,
        "source_provenance": profile.source_provenance,
        "ambiguity_level": profile.ambiguity_level,
        "is_fallback": profile.is_fallback,
    }
    iv = Interview(
        user_id=user.id, question_version_id=sel.version.id,
        company_slug=profile.company_slug, role_slug=profile.role_slug,
        difficulty=sel.version.difficulty, target_topic=body.target_topic,
        phase="clarify", status="active", hint_level=0,
        state_json={
            "match_reason": sel.match_reason, "profile_match": profile_info,
            "summary": "", "clarification_notes": [],
        },
    )
    db.add(iv)
    db.flush()
    opening = InterviewTurn(
        interview_id=iv.id, turn_index=0, speaker="interviewer",
        phase="clarify", content=reply, model_used=model_used,
    )
    db.add(opening)
    db.commit()
    db.refresh(iv)
    db.refresh(opening)
    return _interview_out(iv, sel.question, sel.version, [opening])


@router.get("/{interview_id}", response_model=InterviewOut)
def get_interview(
    interview_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> InterviewOut:
    """Restore interview metadata, phase, profile match info, and ordered turns."""
    iv = _get_owned(db, interview_id, user.id)
    q, v = _load_qv(db, iv.question_version_id)
    turns = list(db.scalars(
        select(InterviewTurn).where(InterviewTurn.interview_id == iv.id)
        .order_by(InterviewTurn.turn_index)
    ).all())
    return _interview_out(iv, q, v, turns)


@router.post("/{interview_id}/turns", response_model=PostTurnResponse)
async def post_turn(
    interview_id: int,
    body: PostTurnRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    client: GroqClient = Depends(get_llm_client),
) -> PostTurnResponse:
    """Run one LangGraph step for a candidate turn and atomically persist both turns."""
    iv = _get_owned(db, interview_id, user.id)
    if iv.status in ("completed", "abandoned") or iv.phase == "completed":
        raise HTTPException(status_code=409, detail="Interview is already finished")

    q, v = _load_qv(db, iv.question_version_id)
    existing = list(db.scalars(
        select(InterviewTurn).where(InterviewTurn.interview_id == iv.id)
        .order_by(InterviewTurn.turn_index)
    ).all())
    next_idx = (existing[-1].turn_index + 1) if existing else 0
    safe_turns = [
        SafeTurn(speaker=t.speaker, phase=t.phase, content=t.content) for t in existing  # type: ignore[arg-type]
    ] + [SafeTurn(speaker="candidate", phase=iv.phase, content=body.message)]

    state = dict(iv.state_json or {})
    try:
        out = await run_interview_turn(
            client, phase=iv.phase, hint_level=iv.hint_level, language=body.language,
            candidate_code=body.candidate_code, latest_verdict=body.latest_verdict,
            summary=str(state.get("summary") or ""), question=_safe_q(q, v), turns=safe_turns,
        )
    except LLMRateLimitError as exc:
        raise HTTPException(status_code=429, detail="LLM rate limit exceeded") from exc
    except LLMUnavailableError as exc:
        raise HTTPException(status_code=503, detail="LLM service unavailable") from exc

    cand_turn = InterviewTurn(
        interview_id=iv.id, turn_index=next_idx, speaker="candidate",
        phase=iv.phase, content=body.message,
    )
    ai_turn = InterviewTurn(
        interview_id=iv.id, turn_index=next_idx + 1, speaker="interviewer",
        phase=out["next_phase"], content=out["reply"], model_used=out["model_used"],
    )
    iv.phase = out["next_phase"]
    iv.hint_level = iv.hint_level + int(out["hint_delta"])
    if iv.phase == "completed":
        iv.status = "completed"
    notes = list(state.get("clarification_notes") or [])
    if out.get("clarification_note"):
        notes.append(str(out["clarification_note"]))
    state["clarification_notes"] = notes[-8:]
    state["summary"] = f"phase={iv.phase}; hints={iv.hint_level}; turns={next_idx + 2}"
    iv.state_json = state

    db.add_all([cand_turn, ai_turn])
    db.commit()
    db.refresh(cand_turn)
    db.refresh(ai_turn)
    return PostTurnResponse(
        interview_id=iv.id, phase=iv.phase, status=iv.status, hint_level=iv.hint_level,
        candidate_turn=_turn_out(cand_turn), interviewer_turn=_turn_out(ai_turn),
    )
