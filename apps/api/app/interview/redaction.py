"""Strict LLM redaction boundary: allowlisted context and secret/canary scrubbing."""

import re
from collections.abc import Sequence
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

_SECRET_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bgsk_[A-Za-z0-9_-]{8,}"), "[REDACTED_API_KEY]"),
    (re.compile(r"\bBearer\s+[A-Za-z0-9._-]{8,}", re.IGNORECASE), "Bearer [REDACTED_TOKEN]"),
)


class SafeExecutionSummary(BaseModel):
    """Allowlisted execution summary safe to pass to LLM prompts."""

    model_config = ConfigDict(extra="forbid")

    mode: Literal["run", "submit"]
    verdict: str
    passed: int
    total: int
    time_ms: int | None = None
    memory_kb: int | None = None
    compile_error: str | None = None


class SafeQuestionContext(BaseModel):
    """Allowlisted public question fields safe for LLM context."""

    model_config = ConfigDict(extra="forbid")

    slug: str
    title: str
    difficulty: str
    statement_md: str
    constraints_md: str
    examples: list[dict[str, Any]] = Field(default_factory=list)


class SafeTurn(BaseModel):
    """Allowlisted dialogue turn safe for LLM context."""

    model_config = ConfigDict(extra="forbid")

    speaker: Literal["interviewer", "candidate", "system"]
    phase: str
    content: str


class SafeLLMContext(BaseModel):
    """Top-level allowlisted payload permitted to enter Phase 3 LLM prompts."""

    model_config = ConfigDict(extra="forbid")

    question: SafeQuestionContext
    language: str
    candidate_code: str
    execution: SafeExecutionSummary | None = None
    turns: list[SafeTurn] = Field(default_factory=list)


def scrub_text(text: str, blocked_literals: Sequence[str] = ()) -> str:
    """Strip API keys, Bearer tokens, and any blocked private canary literals."""
    cleaned = text
    for pattern, replacement in _SECRET_PATTERNS:
        cleaned = pattern.sub(replacement, cleaned)
    for literal in blocked_literals:
        if literal and len(literal) >= 4:
            cleaned = cleaned.replace(literal, "[REDACTED_PRIVATE]")
    return cleaned


def build_safe_llm_context(
    *,
    question: SafeQuestionContext,
    language: str,
    candidate_code: str,
    execution: SafeExecutionSummary | None = None,
    turns: Sequence[SafeTurn] = (),
    blocked_literals: Sequence[str] = (),
) -> SafeLLMContext:
    """Construct a scrubbed, allowlisted SafeLLMContext for LLM prompt rendering."""
    scrubbed_exec = None
    if execution is not None:
        scrubbed_exec = execution.model_copy(
            update={
                "compile_error": (
                    scrub_text(execution.compile_error, blocked_literals)
                    if execution.compile_error is not None
                    else None
                )
            }
        )
    scrubbed_turns = [
        t.model_copy(update={"content": scrub_text(t.content, blocked_literals)})
        for t in turns
    ]
    return SafeLLMContext(
        question=question,
        language=language,
        candidate_code=scrub_text(candidate_code, blocked_literals),
        execution=scrubbed_exec,
        turns=scrubbed_turns,
    )

