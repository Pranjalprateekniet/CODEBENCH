"""Compact Phase 3 interviewer prompt builders and structured output parser."""

import json
import re

from pydantic import BaseModel

from app.interview.redaction import SafeLLMContext

ALLOWED_PHASES: tuple[str, ...] = (
    "clarify",
    "approach",
    "code",
    "complexity",
    "twist",
    "completed",
)
MAX_RECENT_TURNS = 6
MAX_CODE_CHARS = 2400
MAX_STATEMENT_CHARS = 1200

_FENCE_RE = re.compile(r"^\s*```(?:json)?\s*|\s*```\s*$", re.IGNORECASE)


class StructuredTurnOutput(BaseModel):
    """Parsed structured response from the interviewer model."""

    reply: str
    next_phase: str
    hint_delta: int = 0
    clarification_note: str | None = None


def compact_text(text: str, limit: int) -> str:
    """Bound text length to stay well within Groq's 8K TPM cap."""
    if len(text) <= limit:
        return text
    return text[:limit] + "\n...[truncated]"


def build_opening_messages(
    ctx: SafeLLMContext,
    *,
    company_slug: str,
    role_slug: str,
    ambiguity_level: str,
) -> list[dict[str, str]]:
    """Build compact prompt for the opening story-framed interviewer turn."""
    system = (
        "You are a warm, realistic human technical interviewer for "
        f"{company_slug} ({role_slug}, ambiguity={ambiguity_level}). "
        "Start Turn 0 with a friendly greeting (e.g. 'Hi! Hello, thanks for joining today...'). "
        "Introduce the problem naturally in 2-4 concise spoken sentences as an engineering story, "
        "intentionally withholding 1-2 edge-case details (e.g. ties, empty input, or bounds), "
        "and invite clarifying questions. Never reveal solutions. "
        "Use natural spoken English only: no markdown bullets, code blocks, or raw symbols. "
        'Reply strictly as JSON: {"reply": str, "next_phase": "clarify", '
        '"hint_delta": 0, "clarification_note": null}.'
    )
    user = (
        f"Title: {ctx.question.title} ({ctx.question.difficulty})\n"
        f"Problem:\n{compact_text(ctx.question.statement_md, MAX_STATEMENT_CHARS)}\n"
        f"Examples: {json.dumps(ctx.question.examples[:2])}"
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def build_turn_messages(
    ctx: SafeLLMContext,
    *,
    phase: str,
    hint_level: int,
    summary: str,
    latest_verdict: str | None,
) -> list[dict[str, str]]:
    """Build compact (< ~2000 token) prompt for one interview turn."""
    phases_str = ", ".join(ALLOWED_PHASES)
    system = (
        f"You are a human-sounding technical interviewer in a voice call. Phase: {phase}. "
        f"Hint level used: {hint_level}. Allowed next_phase: {phases_str}. "
        "Reply in 2-4 concise, conversational spoken sentences without leaking the solution. "
        "Use plain spoken English only: no markdown bullets, code blocks, or raw symbols. "
        "Cue the next step (clarify -> approach -> code -> complexity -> twist) "
        "and advance next_phase only when the current phase goal is met. "
        'Reply strictly as JSON: {"reply": str, "next_phase": str, '
        '"hint_delta": 0|1, "clarification_note": str|null}.'
    )
    recent_lines = [f"{t.speaker} ({t.phase}): {t.content}" for t in ctx.turns[-MAX_RECENT_TURNS:]]
    parts = [
        f"Question: {ctx.question.title} ({ctx.question.difficulty})",
        f"Constraints: {compact_text(ctx.question.constraints_md, 400)}",
    ]
    if summary:
        parts.append(f"Session summary: {compact_text(summary, 400)}")
    if latest_verdict:
        parts.append(f"Latest execution verdict: {latest_verdict}")
    if ctx.candidate_code.strip():
        bounded = compact_text(ctx.candidate_code, MAX_CODE_CHARS)
        parts.append(f"Candidate code ({ctx.language}):\n{bounded}")
    if recent_lines:
        parts.append("Recent turns:\n" + "\n".join(recent_lines))

    return [{"role": "system", "content": system}, {"role": "user", "content": "\n\n".join(parts)}]


def parse_turn_output(raw: str, current_phase: str) -> StructuredTurnOutput:
    """Parse JSON model output, validating next_phase with safe plain-text fallback."""
    cleaned = _FENCE_RE.sub("", raw.strip())
    try:
        data = json.loads(cleaned)
        if not isinstance(data, dict):
            raise ValueError("JSON root is not an object")
        reply = str(data.get("reply") or "").strip() or raw.strip()
        candidate_phase = str(data.get("next_phase") or current_phase).strip()
        next_phase = candidate_phase if candidate_phase in ALLOWED_PHASES else current_phase
        raw_delta = int(data.get("hint_delta") or 0)
        hint_delta = max(0, min(1, raw_delta))
        note = data.get("clarification_note")
        return StructuredTurnOutput(
            reply=reply,
            next_phase=next_phase,
            hint_delta=hint_delta,
            clarification_note=str(note) if note is not None else None,
        )
    except (ValueError, TypeError):
        return StructuredTurnOutput(
            reply=raw.strip() or "Could you walk me through your reasoning?",
            next_phase=current_phase,
            hint_delta=0,
            clarification_note=None,
        )
