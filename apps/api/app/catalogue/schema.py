"""Pydantic v2 schema and loader for versioned question JSON files."""

import hashlib
import json
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

REQUIRED_LANGUAGES = ("java", "python", "cpp")


class QuestionExample(BaseModel):
    input: str = Field(min_length=1)
    output: str = Field(min_length=1)
    explanation: str | None = None


class SourceMetadata(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    url: str | None = None
    licence: str | None = Field(default=None, max_length=80)
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)


class QuestionPayload(BaseModel):
    """Canonical schema for content/questions/*.json files."""

    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=160)
    version: int = Field(default=1, ge=1)
    title: str = Field(min_length=1, max_length=200)
    difficulty: Literal["easy", "medium", "hard"]
    topics: list[str] = Field(min_length=1)
    statement_md: str = Field(min_length=1)
    constraints_md: str = Field(min_length=1)
    examples: list[QuestionExample] = Field(min_length=1)
    starter_code: dict[str, str]
    signature: dict[str, Any] = Field(default_factory=dict)
    limits: dict[str, Any] = Field(
        default_factory=lambda: {"time_ms": 2000, "memory_kb": 262144}
    )
    source_metadata: SourceMetadata | None = None

    @field_validator("topics")
    @classmethod
    def validate_topics(cls, value: list[str]) -> list[str]:
        cleaned = [t.strip() for t in value if t.strip()]
        if not cleaned:
            raise ValueError("topics must contain at least one non-empty entry")
        return list(dict.fromkeys(cleaned))

    @field_validator("starter_code")
    @classmethod
    def validate_starter_code(cls, value: dict[str, str]) -> dict[str, str]:
        missing = [lang for lang in REQUIRED_LANGUAGES if not value.get(lang, "").strip()]
        if missing:
            raise ValueError(f"starter_code missing non-empty entries for: {', '.join(missing)}")
        return value


def compute_content_hash(payload: QuestionPayload) -> str:
    """Return a deterministic SHA-256 hex digest for a validated question."""
    canonical = json.dumps(
        payload.model_dump(exclude={"source_metadata"}),
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def load_question_file(path: Path) -> QuestionPayload:
    """Read and validate a single question JSON file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return QuestionPayload.model_validate(data)

