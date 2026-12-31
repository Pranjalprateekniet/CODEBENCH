from pathlib import Path
"""Offline tests for P3-01: interview models, redaction boundary, and Groq client."""

import asyncio
import json
import logging

import httpx
import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory
from pydantic import ValidationError
from sqlalchemy import create_engine, event, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session

from app.db.interview_models import CompanyProfile, Interview, InterviewTurn
from app.db.models import Base, Question, QuestionVersion, User
from app.interview.llm_client import (
    GroqClient,
    LLMRateLimitError,
    LLMSettings,
    LLMUnavailableError,
)
from app.interview.redaction import (
    SafeExecutionSummary,
    SafeQuestionContext,
    SafeTurn,
    build_safe_llm_context,
)


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_type: JSONB, _compiler: object, **_kw: object) -> str:
    return "JSON"


def _sqlite_session() -> Session:
    engine = create_engine("sqlite://")

    @event.listens_for(engine, "connect")
    def _fk_on(dbapi_conn: object, _rec: object) -> None:
        dbapi_conn.execute("PRAGMA foreign_keys=ON")  # type: ignore[attr-defined]

    Base.metadata.create_all(engine)
    return Session(engine)


def test_interview_models_constraints_cascade_and_alembic_head() -> None:
    cfg = Config("alembic.ini") if False else Config()
    cfg.set_main_option("script_location", str(Path(__file__).resolve().parents[1] / "migrations"))
    scripts = ScriptDirectory.from_config(cfg)
    head = scripts.get_current_head()
    assert head == "0004_phase3_interviews"

    with _sqlite_session() as db:
        u = User(email="p3@codebench.local", role="candidate")
        q = Question(slug="p3-q", status="published")
        db.add_all([u, q])
        db.flush()
        v = QuestionVersion(
            question_id=q.id, version=1, kind="classic", title="Q", statement="S",
            difficulty="easy", constraints="-", examples=[],
            signature={"name": "f", "params": [], "returns": "int"},
            starter_code={"python": "pass"}, limits={"time_ms": 2000}, content_hash="c" * 64,
        )
        db.add(v)
        db.flush()

        db.add(CompanyProfile(
            company_slug="acme", role_slug="swe", topic_weights={"arrays": 0.5},
            difficulty_mix={"easy": 1.0}, rubric_emphasis={"clarity": 0.5},
            confidence_score=0.8, source_provenance="manual",
        ))
        db.commit()

        with pytest.raises(IntegrityError):
            db.add(CompanyProfile(
                company_slug="acme", role_slug="swe", topic_weights={},
                difficulty_mix={}, rubric_emphasis={}, confidence_score=0.5,
                source_provenance="dup",
            ))
            db.commit()
        db.rollback()

        iv = Interview(
            user_id=u.id, question_version_id=v.id, company_slug="acme",
            role_slug="swe", difficulty="easy", state_json={"step": 0},
        )
        db.add(iv)
        db.flush()
        db.add(InterviewTurn(
            interview_id=iv.id, turn_index=0, speaker="interviewer", phase="clarify", content="Hi"
        ))
        db.commit()

        db.delete(iv)
        db.commit()
        assert db.scalars(select(InterviewTurn)).all() == []


def test_redaction_boundary_forbids_extras_and_scrubs_secrets_and_canaries() -> None:
    with pytest.raises(ValidationError):
        SafeQuestionContext(
            slug="s", title="t", difficulty="easy", statement_md="m", constraints_md="c",
            private_cases=[{"input": [1]}],  # type: ignore[call-arg]
        )
    with pytest.raises(ValidationError):
        SafeExecutionSummary(
            mode="submit", verdict="Wrong Answer", passed=0, total=1,
            stdout="CANARY_STDOUT",  # type: ignore[call-arg]
        )

    q_ctx = SafeQuestionContext(
        slug="s", title="t", difficulty="easy", statement_md="m", constraints_md="c",
    )
    exec_sum = SafeExecutionSummary(
        mode="submit", verdict="Compilation Error", passed=0, total=1,
        compile_error="Error near CANARY_PRIV_EXP and Bearer tok_secret_12345",
    )
    ctx = build_safe_llm_context(
        question=q_ctx,
        language="python",
        candidate_code="# key gsk_supersecretkey999\n# CANARY_REF_SOL",
        execution=exec_sum,
        turns=[SafeTurn(speaker="candidate", phase="code", content="input was CANARY_PRIV_IN")],
        blocked_literals=("CANARY_PRIV_IN", "CANARY_PRIV_EXP", "CANARY_REF_SOL"),
    )
    dumped = ctx.model_dump_json()
    for forbidden in ("gsk_supersecretkey999", "tok_secret_12345", "CANARY_PRIV_IN", "CANARY_PRIV_EXP", "CANARY_REF_SOL"):  # noqa: E501
        assert forbidden not in dumped


def test_groq_client_happy_path_and_429_fallback(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    seen_models: list[str] = []
    secret_key = "gsk_live_canary_secret_key_xyz"

    def handler_ok_after_429(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == f"Bearer {secret_key}"
        body = json.loads(request.content.decode("utf-8"))
        seen_models.append(body["model"])
        if len(seen_models) == 1:
            return httpx.Response(429, json={"error": {"message": "rate limit"}})
        return httpx.Response(200, json={
            "model": body["model"],
            "choices": [{"message": {"content": "Ask about constraints."}}],
            "usage": {"prompt_tokens": 12, "completion_tokens": 5},
        })

    settings = LLMSettings(
        groq_base_url="https://custom.example/v1",
        groq_api_key=secret_key,
        groq_fast_model="model-fast",
        groq_fallback_model="model-fallback",
    )
    client = GroqClient(settings=settings, transport=httpx.MockTransport(handler_ok_after_429))
    res = asyncio.run(client.chat([{"role": "user", "content": "hi"}], tier="fast"))
    assert seen_models == ["model-fast", "model-fallback"]
    assert res.used_fallback is True
    assert res.model_used == "model-fallback"
    assert res.content == "Ask about constraints."

    # Both primary and fallback 429 -> LLMRateLimitError without retry loop or key leak
    def handler_always_429(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": "still limited"})

    c2 = GroqClient(settings=settings, transport=httpx.MockTransport(handler_always_429))
    with pytest.raises(LLMRateLimitError) as exc_info:
        asyncio.run(c2.chat([{"role": "user", "content": "hi"}]))
    assert secret_key not in str(exc_info.value)
    assert secret_key not in caplog.text

    def handler_500(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text=f"bad {secret_key}")

    c3 = GroqClient(settings=settings, transport=httpx.MockTransport(handler_500))
    with pytest.raises(LLMUnavailableError) as exc2:
        asyncio.run(c3.chat([{"role": "user", "content": "hi"}]))
    assert secret_key not in str(exc2.value)
    assert secret_key not in caplog.text

