"""Tests for P2-07 async jobs, Idempotency-Key deduplication, rate limits, and ownership."""

import asyncio
import time
from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.catalogue.importer import import_directory
from app.db.execution_models import TestCase
from app.db.models import Base, Question, User
from app.db.session import get_db
from app.execution.jobs import JobStore, get_job_store, get_session_factory
from app.execution.judge0_client import Judge0SubmissionResult
from app.execution.rate_limit import SlidingWindowLimiter, get_rate_limiter
from app.execution.router import get_judge0_client, get_poll_sleep
from app.main import app

QUESTIONS_DIR = Path(__file__).resolve().parents[3] / "content" / "questions"
PY_SRC = "class Solution:\n    pass\n"


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_type: JSONB, _compiler: object, **_kw: object) -> str:
    return "JSON"


class CountingJudge0:
    def __init__(self, delay_sec: float = 0.0) -> None:
        self.calls, self.delay_sec, self.last_source = 0, delay_sec, ""

    async def create_submission(
        self, *, language_id: int, source_code: str, stdin: str = "", limits: Any = None
    ) -> str:
        self.calls += 1
        self.last_source = source_code
        if self.delay_sec:
            await asyncio.sleep(self.delay_sec)
        return f"tok-{self.calls}"

    async def get_submission(self, token: str) -> Judge0SubmissionResult:
        for line in self.last_source.splitlines():
            if "__CB_" in line:
                s = line.index("__CB_")
                d = line[s : line.index("__", s + 5) + 2]
                return Judge0SubmissionResult(
                    token=token, status_id=3, status_description="Accepted",
                    stdout=f"{d}:0:[0, 1]\n",
                )
        raise AssertionError("Delimiter missing")


@pytest.fixture()
def env() -> Generator[tuple[TestClient, dict[str, Any]], None, None]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    sf = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    with sf() as db:
        import_directory(db, QUESTIONS_DIR, dev_user_email="dev@codebench.local", app_env="dev")
        db.add(User(email="other@codebench.local", role="candidate"))
        q = db.scalar(select(Question).where(Question.slug == "pair-sum-indices"))
        assert q is not None and q.current_version_id is not None
        db.add_all([
            TestCase(version_id=q.current_version_id, visibility="public", ordinal=1,
                     input_json=[[2, 7], 9], expected_json=[0, 1]),
            TestCase(version_id=q.current_version_id, visibility="private", ordinal=1,
                     input_json=[[2, 7], 9], expected_json=[0, 1]),
        ])
        db.commit()

    state: dict[str, Any] = {
        "client": CountingJudge0(), "store": JobStore(max_jobs=500, deadline_sec=5.0),
        "limiter": SlidingWindowLimiter(),
    }

    async def _no_sleep(_sec: float) -> None:
        return None

    def _override_db() -> Generator[Session, None, None]:
        with sf() as s:
            yield s
    app.dependency_overrides.update({
        get_db: _override_db, get_judge0_client: lambda: state["client"],
        get_poll_sleep: lambda: _no_sleep, get_job_store: lambda: state["store"],
        get_rate_limiter: lambda: state["limiter"], get_session_factory: lambda: sf,
    })
    try:
        with TestClient(app) as client:
            yield client, state
    finally:
        app.dependency_overrides.clear()

def test_idempotency_replay_run_and_submit(env: tuple[TestClient, dict[str, Any]]) -> None:
    client, state = env
    for mode in ("run", "submit"):
        before = state["client"].calls
        r1 = client.post(
            f"/api/code/{mode}", headers={"Idempotency-Key": f"key-{mode}"},
            json={"slug": "pair-sum-indices", "language": "python", "source_code": PY_SRC},
        )
        r2 = client.post(
            f"/api/code/{mode}", headers={"Idempotency-Key": f"key-{mode}"},
            json={"slug": "pair-sum-indices", "language": "python", "source_code": PY_SRC},
        )
        assert r1.status_code == 202 and r2.status_code == 202
        assert r1.json()["job_id"] == r2.json()["job_id"]
        job = _wait_job(client, r1.json()["job_id"])
        assert job["status"] == "completed" and job["result"]["verdict"] == "Accepted"
        assert state["client"].calls == before + 1


def test_job_ownership_and_404(
    env: tuple[TestClient, dict[str, Any]], monkeypatch: pytest.MonkeyPatch
) -> None:
    client, _state = env
    assert client.get("/api/code/jobs/missing-id").status_code == 404
    r = client.post(
        "/api/code/run",
        json={"slug": "pair-sum-indices", "language": "python", "source_code": PY_SRC},
    )
    job_id = r.json()["job_id"]
    assert client.get(f"/api/code/jobs/{job_id}").status_code == 200
    monkeypatch.setenv("DEV_USER_EMAIL", "other@codebench.local")
    assert client.get(f"/api/code/jobs/{job_id}").status_code == 404


def test_rate_limits_and_replay_bypass(env: tuple[TestClient, dict[str, Any]]) -> None:
    client, _state = env
    for i in range(10):
        assert client.post(
            "/api/code/run", headers={"Idempotency-Key": f"run-{i}"},
            json={"slug": "pair-sum-indices", "language": "python", "source_code": PY_SRC},
        ).status_code == 202
    blocked_run = client.post(
        "/api/code/run",
        json={"slug": "pair-sum-indices", "language": "python", "source_code": PY_SRC},
    )
    assert blocked_run.status_code == 429 and int(blocked_run.headers["Retry-After"]) >= 1
    assert client.post(
        "/api/code/run", headers={"Idempotency-Key": "run-0"},
        json={"slug": "pair-sum-indices", "language": "python", "source_code": PY_SRC},
    ).status_code == 202

    for i in range(3):
        assert client.post(
            "/api/code/submit", headers={"Idempotency-Key": f"sub-{i}"},
            json={"slug": "pair-sum-indices", "language": "python", "source_code": PY_SRC},
        ).status_code == 202
    blocked_sub = client.post(
        "/api/code/submit",
        json={"slug": "pair-sum-indices", "language": "python", "source_code": PY_SRC},
    )
    assert blocked_sub.status_code == 429 and int(blocked_sub.headers["Retry-After"]) >= 1


def test_job_timeout_and_crash_sanitized(
    env: tuple[TestClient, dict[str, Any]], monkeypatch: pytest.MonkeyPatch
) -> None:
    client, state = env
    state["store"] = JobStore(max_jobs=500, deadline_sec=0.02)
    state["client"] = CountingJudge0(delay_sec=0.2)
    r_timeout = client.post(
        "/api/code/run",
        json={"slug": "pair-sum-indices", "language": "python", "source_code": PY_SRC},
    )
    job_t = _wait_job(client, r_timeout.json()["job_id"])
    assert job_t["status"] == "failed" and "timed out" in job_t["error"].lower()

    async def _boom(*_args: Any, **_kwargs: Any) -> Any:
        raise RuntimeError("SECRET_INTERNAL_STACK_DETAIL")

    monkeypatch.setattr("app.execution.router.execute_run", _boom)
    r_crash = client.post(
        "/api/code/run",
        json={"slug": "pair-sum-indices", "language": "python", "source_code": PY_SRC},
    )
    polled = _wait_job(client, r_crash.json()["job_id"])
    assert polled["status"] == "failed"
    assert "SECRET_INTERNAL_STACK_DETAIL" not in (polled["error"] or "")


def _wait_job(client: TestClient, job_id: str) -> dict[str, Any]:
    job = client.get(f"/api/code/jobs/{job_id}").json()
    for _ in range(30):
        if job["status"] in ("completed", "failed"):
            return job
        time.sleep(0.01)
        job = client.get(f"/api/code/jobs/{job_id}").json()
    return job
