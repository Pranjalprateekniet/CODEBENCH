"""Phase 2 security gate: access controls, bounds, SQL view, and Judge0 infra invariants."""

from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi import Header
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.catalogue.drafts import get_current_user
from app.db.execution_models import TestCase
from app.db.models import Base, Question, QuestionVersion, User
from app.db.session import get_db
from app.execution.jobs import JobStore, get_job_store, get_session_factory
from app.execution.rate_limit import SlidingWindowLimiter, get_rate_limiter
from app.execution.router import get_judge0_client, get_poll_sleep
from app.execution.verdicts import MAX_SOURCE_BYTES
from app.main import app

ROOT_DIR = Path(__file__).resolve().parents[3]


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_type: JSONB, _compiler: object, **_kw: object) -> str:
    return "JSON"


@pytest.fixture()
def boundary_env() -> Generator[tuple[TestClient, sessionmaker[Session]], None, None]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    sl = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    with sl() as db:
        db.add_all([
            User(email="alice@codebench.local", role="candidate"),
            User(email="bob@codebench.local", role="candidate"),
        ])
        q = Question(slug="bound-q", status="published")
        db.add(q)
        db.flush()
        v = QuestionVersion(
            question_id=q.id, version=1, kind="classic", title="Bound Q",
            statement="Solve.", difficulty="easy", constraints="-", examples=[],
            signature={"name": "solve", "params": [], "returns": "int"},
            starter_code={"python": "class Solution: pass"},
            limits={"time_ms": 2000, "memory_kb": 262144}, content_hash="b" * 64,
        )
        db.add(v)
        db.flush()
        q.current_version_id = v.id
        db.add(TestCase(
            version_id=v.id, visibility="public", ordinal=1, input_json=[], expected_json=1,
        ))
        db.add(TestCase(
            version_id=v.id, visibility="private", ordinal=1,
            input_json=["CANARY_PRIV_VIEW"], expected_json=2,
        ))
        db.commit()

    def _override_user(x_dev_user: str = Header(default="alice@codebench.local")) -> User:
        with sl() as db:
            user = db.scalar(select(User).where(User.email == x_dev_user))
            assert user is not None
            return user

    app.dependency_overrides[get_db] = lambda: (yield from _db_gen(sl))
    app.dependency_overrides[get_current_user] = _override_user
    app.dependency_overrides[get_session_factory] = lambda: sl
    app.dependency_overrides[get_judge0_client] = lambda: object()
    app.dependency_overrides[get_job_store] = lambda: JobStore()
    app.dependency_overrides[get_rate_limiter] = lambda: SlidingWindowLimiter()
    app.dependency_overrides[get_poll_sleep] = lambda: (lambda _s: None)
    try:
        with TestClient(app) as client:
            yield client, sl
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)


def _db_gen(sl: sessionmaker[Session]) -> Generator[Session, None, None]:
    with sl() as db:
        yield db


def test_access_and_payload_boundary_controls(
    boundary_env: tuple[TestClient, sessionmaker[Session]],
) -> None:
    client, _ = boundary_env

    # Cross-user job isolation returns 404
    r = client.post(
        "/api/code/run",
        json={"slug": "bound-q", "language": "python", "source_code": "class Solution: pass"},
        headers={"X-Dev-User": "alice@codebench.local"},
    )
    assert r.status_code == 202
    job_id = r.json()["job_id"]
    other = client.get(f"/api/code/jobs/{job_id}", headers={"X-Dev-User": "bob@codebench.local"})
    assert other.status_code == 404

    # Oversized source_code (> 64 KB) rejected with 422 before enqueueing
    oversized = "a" * (MAX_SOURCE_BYTES + 1)
    for mode in ("run", "submit"):
        bad = client.post(
            f"/api/code/{mode}",
            json={"slug": "bound-q", "language": "python", "source_code": oversized},
            headers={"X-Dev-User": "alice@codebench.local"},
        )
        assert bad.status_code == 422

    # Invalid language or missing slug rejected cleanly without 500
    bad_lang = client.post(
        "/api/code/run",
        json={"slug": "bound-q", "language": "ruby", "source_code": "puts 1"},
        headers={"X-Dev-User": "alice@codebench.local"},
    )
    assert bad_lang.status_code == 422

    bad_slug = client.post(
        "/api/code/run",
        json={"slug": "no-such-question", "language": "python", "source_code": "x = 1"},
        headers={"X-Dev-User": "alice@codebench.local"},
    )
    assert bad_slug.status_code == 404


def test_public_test_cases_sql_view_excludes_private_rows(
    boundary_env: tuple[TestClient, sessionmaker[Session]],
) -> None:
    _, sl = boundary_env
    with sl() as db:
        db.execute(text("""
            CREATE VIEW public_test_cases AS
            SELECT id, version_id, ordinal, input_json, expected_json, comparator, category
            FROM test_cases
            WHERE visibility = 'public'
        """))
        rows = db.execute(text("SELECT input_json FROM public_test_cases")).fetchall()
        assert len(rows) == 1
        assert "CANARY_PRIV_VIEW" not in str(rows)


def test_infra_judge0_and_gitignore_security_invariants() -> None:
    compose = (ROOT_DIR / "infra" / "judge0" / "docker-compose.yml").read_text(encoding="utf-8")
    assert compose.count("judge0/judge0:1.13.1") == 2
    assert "judge0/judge0:latest" not in compose
    assert '"127.0.0.1:2358:2358"' in compose

    conf = (ROOT_DIR / "infra" / "judge0" / "judge0.conf.example").read_text(encoding="utf-8")
    assert "ENABLE_NETWORK=false" in conf
    assert "ALLOW_ENABLE_NETWORK=false" in conf
    assert "AUTHN_HEADER=X-Auth-Token" in conf
    assert "AUTHN_TOKEN=replace-with-strong-random-token" in conf
    assert "POSTGRES_PASSWORD=replace-with-strong-postgres-password" in conf
    assert "REDIS_PASSWORD=replace-with-strong-redis-password" in conf

    gitignore = (ROOT_DIR / ".gitignore").read_text(encoding="utf-8")
    assert ".env" in gitignore
    assert "infra/judge0/judge0.conf" in gitignore
