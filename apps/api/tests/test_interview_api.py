"""Offline tests for P3-02: selector, LangGraph state machine, REST endpoints, and redaction."""

import json
from collections.abc import Iterator

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.catalogue.drafts import get_current_user
from app.db.execution_models import ReferenceSolution, TestCase
from app.db.interview_models import CompanyProfile
from app.db.models import Base, Question, QuestionTopic, QuestionVersion, Topic, User
from app.db.session import get_db
from app.interview.llm_client import GroqClient, LLMSettings
from app.interview.router import get_llm_client
from app.interview.selector import resolve_company_profile, select_question
from app.main import app


@compiles(JSONB, "sqlite")
def _compile_jsonb(_type: JSONB, _compiler: object, **_kw: object) -> str:
    return "JSON"


def _make_db() -> tuple[sessionmaker[Session], User, User, QuestionVersion]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )

    @event.listens_for(engine, "connect")
    def _fk_on(conn: object, _rec: object) -> None:
        conn.execute("PRAGMA foreign_keys=ON")  # type: ignore[attr-defined]

    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    with SessionLocal() as db:
        u1 = User(email="cand1@codebench.local", role="candidate")
        u2 = User(email="cand2@codebench.local", role="candidate")
        t_arr = Topic(name="arrays")
        q1 = Question(slug="two-sum", status="published")
        db.add_all([u1, u2, t_arr, q1])
        db.flush()
        v1 = QuestionVersion(
            question_id=q1.id, version=1, kind="classic", title="Two Sum",
            statement="Find two indices summing to target.", difficulty="easy",
            constraints="2 <= n <= 10^4", examples=[{"input": "[2,7],9", "output": "[0,1]"}],
            signature={"name": "twoSum", "params": [], "returns": "int[]"},
            starter_code={"python": "def solve(): pass"}, limits={"time_ms": 2000},
            content_hash="a" * 64,
        )
        db.add(v1)
        db.flush()
        q1.current_version_id = v1.id
        db.add(QuestionTopic(question_id=q1.id, topic_id=t_arr.id))
        db.add(CompanyProfile(
            company_slug="acme", role_slug="swe", topic_weights={"arrays": 0.7},
            difficulty_mix={"easy": 0.5, "medium": 0.5}, rubric_emphasis={"clarity": 0.5},
            ambiguity_level="high", confidence_score=0.9, source_provenance="seeded",
        ))
        db.add(TestCase(
            version_id=v1.id, visibility="private", ordinal=1,
            input_json={"canary": "PRIVATE_CANARY_INPUT_999"},
            expected_json={"canary": "PRIVATE_CANARY_EXPECTED_888"},
        ))
        db.add(ReferenceSolution(
            version_id=v1.id, language="python",
            source="def ref(): return 'PRIVATE_REF_SOLUTION_777'",
        ))
        db.commit()
        db.refresh(u1)
        db.refresh(u2)
        db.refresh(v1)
        return SessionLocal, u1, u2, v1


def _mock_groq(
    replies: list[dict[str, object]], seen_payloads: list[dict[str, object]]
) -> GroqClient:
    idx = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal idx
        payload = json.loads(request.content.decode())
        seen_payloads.append(payload)
        if idx >= len(replies):
            return httpx.Response(429, json={"error": "rate_limited"})
        item = replies[idx]
        idx += 1
        return httpx.Response(
            200,
            json={
                "model": payload["model"],
                "choices": [{"message": {"content": json.dumps(item)}}],
                "usage": {"prompt_tokens": 50, "completion_tokens": 20},
            },
        )

    settings = LLMSettings(
        groq_api_key="gsk_test_key_12345",
        groq_fast_model="fast-model",
        groq_reasoning_model="reasoning-model",
        groq_fallback_model="fallback-model",
    )
    return GroqClient(settings=settings, transport=httpx.MockTransport(handler))


@pytest.fixture()
def api_ctx() -> Iterator[tuple[TestClient, sessionmaker[Session], User, User]]:
    SessionLocal, u1, u2, _ = _make_db()
    active_user = {"user": u1}

    def override_db() -> Iterator[Session]:
        with SessionLocal() as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = lambda: active_user["user"]
    yield TestClient(app), SessionLocal, u1, u2, active_user  # type: ignore[misc]
    app.dependency_overrides.clear()


def test_selector_cascade_and_profile_fallback() -> None:
    SessionLocal, _, _, _ = _make_db()
    with SessionLocal() as db:
        exact_prof = resolve_company_profile(db, "acme", "swe")
        assert not exact_prof.is_fallback and exact_prof.confidence_score == 0.9
        blended = resolve_company_profile(db, "unknown-co", "swe")
        assert blended.is_fallback and blended.confidence_score < 0.5
        q_exact = select_question(db, difficulty="easy", target_topic="arrays")
        assert q_exact.match_reason == "exact"
        q_rel_t = select_question(db, difficulty="easy", target_topic="graphs")
        assert q_rel_t.match_reason == "relaxed_topic"
        q_rel_d = select_question(db, difficulty="hard", target_topic="arrays")
        assert q_rel_d.match_reason == "relaxed_difficulty"
        q_fb = select_question(db, difficulty="hard", target_topic="graphs")
        assert q_fb.match_reason == "fallback"


def test_multi_turn_transitions_canary_and_isolation(api_ctx: tuple) -> None:
    client, _, _, u2, active_user = api_ctx
    seen: list[dict[str, object]] = []
    replies: list[dict[str, object]] = [
        {"reply": "Story intro: empty array?", "next_phase": "clarify", "hint_delta": 0},
        {"reply": "Good question. Share your approach.", "next_phase": "approach", "hint_delta": 0},
        {"reply": "Invalid phase test.", "next_phase": "bogus_phase", "hint_delta": 1},
        {"reply": "Great, start coding.", "next_phase": "code", "hint_delta": 0},
        {"reply": "Now analyze time/space.", "next_phase": "complexity", "hint_delta": 0},
        {"reply": "What if input is streaming?", "next_phase": "twist", "hint_delta": 0},
        {"reply": "Well done, interview complete.", "next_phase": "completed", "hint_delta": 0},
    ]
    mock_client = _mock_groq(replies, seen)
    app.dependency_overrides[get_llm_client] = lambda: mock_client

    create = client.post(
        "/api/interviews",
        json={
            "company_slug": "acme", "role_slug": "swe",
            "difficulty": "easy", "target_topic": "arrays",
        },
    )
    assert create.status_code == 201
    iv_id = create.json()["id"]
    assert create.json()["turns"][0]["turn_index"] == 0

    for msg, expected_phase in [
        ("Are duplicates allowed?", "approach"),
        ("I will use a hash map.", "approach"),  # bogus_phase -> stays in approach
        ("Hash map is O(n).", "code"),
        ("Here is my code.", "complexity"),
        ("O(n) time and space.", "twist"),
        ("Use a sliding window for streaming.", "completed"),
    ]:
        resp = client.post(
            f"/api/interviews/{iv_id}/turns",
            json={"message": msg, "candidate_code": "key = 'gsk_secret_1234567890'"},
        )
        assert resp.status_code == 200
        assert resp.json()["phase"] == expected_phase

    assert seen[0]["model"] == "fast-model"
    assert seen[-2]["model"] == "reasoning-model"
    assert seen[-1]["model"] == "reasoning-model"

    # Completed interview rejects further turns with 409
    done_resp = client.post(f"/api/interviews/{iv_id}/turns", json={"message": "more"})
    assert done_resp.status_code == 409

    # Session restores from DB with monotonic turn_index 0..12
    restored = client.get(f"/api/interviews/{iv_id}")
    assert restored.status_code == 200
    assert restored.json()["status"] == "completed"
    assert [t["turn_index"] for t in restored.json()["turns"]] == list(range(13))

    # Redaction canary: private test, reference solution, and gsk_ secret never reach LLM or HTTP
    serialized = json.dumps(seen) + restored.text
    canaries = (
        "PRIVATE_CANARY_INPUT_999",
        "PRIVATE_CANARY_EXPECTED_888",
        "PRIVATE_REF_SOLUTION_777",
        "gsk_secret_1234567890",
    )
    for canary in canaries:
        assert canary not in serialized

    # Cross-user 404 isolation
    active_user["user"] = u2
    assert client.get(f"/api/interviews/{iv_id}").status_code == 404
    assert client.post(f"/api/interviews/{iv_id}/turns", json={"message": "hi"}).status_code == 404
