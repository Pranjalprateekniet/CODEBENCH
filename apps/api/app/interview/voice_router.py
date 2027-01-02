"""Phase 3 voice-to-voice interview turn and turn-audio endpoints."""

import base64
import binascii
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.catalogue.drafts import get_current_user
from app.db.interview_models import InterviewTurn
from app.db.models import User
from app.db.session import get_db
from app.interview.graph import run_interview_turn
from app.interview.llm_client import GroqClient, LLMRateLimitError, LLMUnavailableError
from app.interview.redaction import SafeTurn
from app.interview.router import _get_owned, _load_qv, _safe_q, get_llm_client
from app.interview.voice import (
    MAX_AUDIO_BYTES,
    GroqVoiceAdapter,
    VoiceAdapter,
    VoiceValidationError,
)

router = APIRouter(prefix="/interviews", tags=["interview-voice"])

_MAX_B64_CHARS = ((MAX_AUDIO_BYTES + 2) // 3) * 4 + 4


def get_voice_adapter() -> VoiceAdapter:
    """FastAPI dependency returning the active VoiceAdapter (overridable in tests)."""
    return GroqVoiceAdapter()


class TurnAudioResponse(BaseModel):
    interview_id: int
    turn_index: int
    text: str
    audio_b64: str | None = None
    mime_type: str = "audio/wav"
    tts_fallback: bool


class VoiceTurnRequest(BaseModel):
    audio_b64: str = Field(min_length=1)
    mime_type: str = Field(default="audio/webm", max_length=120)
    language: Literal["java", "python", "cpp"] = "python"
    candidate_code: str = ""
    latest_verdict: str | None = Field(default=None, max_length=64)


class VoiceTurnResponse(BaseModel):
    interview_id: int
    status: str
    retry: bool = False
    phase: str | None = None
    hint_level: int | None = None
    transcript: str | None = None
    interviewer_text: str | None = None
    turn_index: int | None = None
    audio_b64: str | None = None
    mime_type: str = "audio/wav"
    tts_fallback: bool = False


def _decode_audio_b64(audio_b64: str) -> bytes:
    compact = "".join(audio_b64.split())
    if not compact:
        raise HTTPException(status_code=422, detail="Audio payload is empty")
    if len(compact) > _MAX_B64_CHARS:
        raise HTTPException(status_code=422, detail="Audio payload exceeds 5 MB limit")
    try:
        raw = base64.b64decode(compact, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(status_code=422, detail="Malformed base64 audio payload") from exc
    if not raw:
        raise HTTPException(status_code=422, detail="Audio payload is empty")
    if len(raw) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=422, detail="Audio payload exceeds 5 MB limit")
    return raw


@router.post("/{interview_id}/turns/{turn_index}/audio", response_model=TurnAudioResponse)
async def synthesize_turn_audio(
    interview_id: int,
    turn_index: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    voice: VoiceAdapter = Depends(get_voice_adapter),
) -> TurnAudioResponse:
    """Synthesize spoken WAV audio for a persisted interviewer turn."""
    iv = _get_owned(db, interview_id, user.id)
    turn = db.scalar(
        select(InterviewTurn).where(
            InterviewTurn.interview_id == iv.id,
            InterviewTurn.turn_index == turn_index,
            InterviewTurn.speaker == "interviewer",
        )
    )
    if turn is None:
        raise HTTPException(status_code=404, detail="Interviewer turn not found")
    wav = await voice.synthesize(turn.content)
    return TurnAudioResponse(
        interview_id=iv.id,
        turn_index=turn.turn_index,
        text=turn.content,
        audio_b64=base64.b64encode(wav).decode("ascii") if wav is not None else None,
        tts_fallback=wav is None,
    )


@router.post("/{interview_id}/voice-turn", response_model=VoiceTurnResponse)
async def post_voice_turn(
    interview_id: int,
    body: VoiceTurnRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    client: GroqClient = Depends(get_llm_client),
    voice: VoiceAdapter = Depends(get_voice_adapter),
) -> VoiceTurnResponse:
    """Transcribe candidate audio, run LangGraph interview turn, and synthesize reply."""
    iv = _get_owned(db, interview_id, user.id)
    if iv.status in ("completed", "abandoned") or iv.phase == "completed":
        raise HTTPException(status_code=409, detail="Interview is already finished")

    audio_bytes = _decode_audio_b64(body.audio_b64)
    try:
        transcript = (await voice.transcribe(audio_bytes, body.mime_type)).strip()
    except VoiceValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except LLMRateLimitError as exc:
        raise HTTPException(status_code=429, detail="STT rate limit exceeded") from exc
    except LLMUnavailableError as exc:
        raise HTTPException(status_code=503, detail="STT service unavailable") from exc

    if not transcript:
        return VoiceTurnResponse(interview_id=iv.id, status="empty_audio", retry=True)

    q, v = _load_qv(db, iv.question_version_id)
    existing = list(db.scalars(
        select(InterviewTurn).where(InterviewTurn.interview_id == iv.id)
        .order_by(InterviewTurn.turn_index)
    ).all())
    next_idx = (existing[-1].turn_index + 1) if existing else 0
    safe_turns = [
        SafeTurn(speaker=t.speaker, phase=t.phase, content=t.content) for t in existing  # type: ignore[arg-type]
    ] + [SafeTurn(speaker="candidate", phase=iv.phase, content=transcript)]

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
        phase=iv.phase, content=transcript,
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
    db.refresh(ai_turn)

    wav = await voice.synthesize(out["reply"])
    return VoiceTurnResponse(
        interview_id=iv.id, phase=iv.phase, status=iv.status, hint_level=iv.hint_level,
        transcript=transcript, interviewer_text=out["reply"], turn_index=ai_turn.turn_index,
        audio_b64=base64.b64encode(wav).decode("ascii") if wav is not None else None,
        tts_fallback=wav is None,
    )

