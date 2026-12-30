"""API tests for POST /api/code/submit, persistence, MLE, and secrecy."""

import json
from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.catalogue.importer import import_directory
from app.db.execution_models import CodeSnapshot, ExecutionResult, TestCase
from app.db.models import Base, Question
from app.db.session import get_db
from app.execution.jobs import JobStore, get_job_store, get_session_factory
from app.execution.judge0_client import Judge0SubmissionResult, Judge0UnavailableError
from app.execution.rate_limit import SlidingWindowLimiter, get_rate_limiter
from app.execution.router import get_judge0_client, get_poll_sleep
from app.execution.submit import is_memory_limit_exceeded
from app.main import app

QUESTIONS_DIR = Path(__file__).resolve().parents[3] / "content" / "questions"
PY_SRC = "class Solution:\n    pass\n"
JAVA_SRC = "class Solution {\n  int x\n}"


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_type: JSONB, _compiler: object, **_kw: object) -> str:
    return "JSON"


class FakeJudge0:
    def __init__(self, results: Any = None, error: Exception | None = None) -> None:
        self.results, self.error = list(results or []), error
        self.last_source, self.last_stdin = "", ""

    async def create_submission(
        self, *, language_id: int, source_code: str, stdin: str = "",
        limits: dict[str, Any] | None = None,
    ) -> str:
        if self.error:
            raise self.error
        self.last_source, self.last_stdin = source_code, stdin
        return "tok-sub"

    async def get_submission(self, token: str) -> Judge0SubmissionResult:
        if self.error:
            raise self.error
        return self.results.pop(0) if len(self.results) > 1 else self.results[0]


def _extract_delim(source: str) -> str:
    for line in source.splitlines():
        if "__CB_" in line:
            start = line.index("__CB_")
            return line[start : line.index("__", start + 5) + 2]
    raise AssertionError("Delimiter not found")


@pytest.fixture()
def env() -> Generator[tuple[TestClient, sessionmaker[Session], dict[str, FakeJudge0]], None, None]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    sf = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    with sf() as db:
        import_directory(db, QUESTIONS_DIR, dev_user_email="dev@codebench.local", app_env="dev")
        q = db.scalar(select(Question).where(Question.slug == "pair-sum-indices"))
        assert q is not None and q.current_version_id is not None
        db.add_all([
            TestCase(version_id=q.current_version_id, visibility="public", ordinal=1,
                     input_json=[[2, 7, 11, 15], 9], expected_json=[0, 1]),
            TestCase(version_id=q.current_version_id, visibility="private", ordinal=1,
                     input_json=[[888881, 2], 888883], expected_json=[0, 1]),
            TestCase(version_id=q.current_version_id, visibility="private", ordinal=2,
                     input_json=[[777771, 3], 777774], expected_json=[0, 1]),
        ])
        db.commit()

    holder: dict[str, FakeJudge0] = {"client": FakeJudge0()}
    async def _no_sleep(_sec: float) -> None:
        return None

    def _override_db() -> Generator[Session, None, None]:
        with sf() as s:
            yield s
    store, limiter = JobStore(), SlidingWindowLimiter({"run": (100, 60.0), "submit": (100, 60.0)})
    app.dependency_overrides.update({
        get_db: _override_db, get_judge0_client: lambda: holder["client"],
        get_poll_sleep: lambda: _no_sleep, get_job_store: lambda: store,
        get_rate_limiter: lambda: limiter, get_session_factory: lambda: sf,
    })
    try:
        with TestClient(app) as client:
            yield client, sf, holder
    finally:
        app.dependency_overrides.clear()


def test_mle_helper_never_flags_passing_run() -> None:
    assert is_memory_limit_exceeded(3, 262_144, None) is False
    assert is_memory_limit_exceeded(11, 262_144, None) is True
    assert is_memory_limit_exceeded(9, 1024, None) is True
    assert is_memory_limit_exceeded(12, 1024, "java.lang.OutOfMemoryError: heap") is True
    assert is_memory_limit_exceeded(11, 1024, "MemoryError") is True
    assert is_memory_limit_exceeded(11, 1024, "terminate: std::bad_alloc") is True

def test_submit_all_verdicts_persistence_and_secrecy(
    env: tuple[TestClient, sessionmaker[Session], dict[str, FakeJudge0]],
) -> None:
    client, sf, holder = env
    class AcceptedFake(FakeJudge0):
        async def get_submission(self, token: str) -> Judge0SubmissionResult:
            d = _extract_delim(self.last_source)
            return Judge0SubmissionResult(
                token=token, status_id=3, status_description="Accepted",
                stdout=f"SECRET_CANDIDATE_STDOUT\n{d}:0:[0, 1]\n{d}:1:[0, 1]\n",
                time="0.03", memory=2048,
            )
    class WrongFake(FakeJudge0):
        async def get_submission(self, token: str) -> Judge0SubmissionResult:
            d = _extract_delim(self.last_source)
            return Judge0SubmissionResult(
                token=token, status_id=3, status_description="Accepted",
                stdout=f"{d}:0:[0, 1]\n{d}:1:[1, 1]\n",
            )

    def _submit(lang: str = "python", src: str = PY_SRC) -> dict[str, Any]:
        acc = client.post(
            "/api/code/submit",
            json={"slug": "pair-sum-indices", "language": lang, "source_code": src},
        )
        assert acc.status_code == 202
        job_id = acc.json()["job_id"]
        job = client.get(f"/api/code/jobs/{job_id}").json()
        for _ in range(20):
            if job["status"] in ("completed", "failed"):
                break
            job = client.get(f"/api/code/jobs/{job_id}").json()
        assert job["status"] == "completed"
        body = job["result"]
        raw = json.dumps(body)
        assert "888881" not in raw and "777771" not in raw
        assert "SECRET_CANDIDATE_STDOUT" not in raw and "SECRET_RUNTIME_STDERR" not in raw
        assert "cases" not in body and "stdout" not in body and "stderr" not in body
        return body

    holder["client"] = AcceptedFake()
    acc = _submit()
    assert acc["verdict"] == "Accepted" and acc["passed"] == 2 and acc["total"] == 2
    holder["client"] = WrongFake()
    wa = _submit()
    assert wa["verdict"] == "Wrong Answer" and wa["passed"] == 1 and wa["total"] == 2
    holder["client"] = FakeJudge0([Judge0SubmissionResult(
        token="t", status_id=6, status_description="CE",
        compile_output="Main.java:10: error: ';' expected",
    )])
    ce = _submit("java", JAVA_SRC)
    assert ce["verdict"] == "Compilation Error" and ce["error_markers"][0]["line"] >= 1
    holder["client"] = FakeJudge0([Judge0SubmissionResult(
        token="t", status_id=11, status_description="RE", stderr="SECRET_RUNTIME_STDERR",
    )])
    assert _submit()["verdict"] == "Runtime Error"
    holder["client"] = FakeJudge0([Judge0SubmissionResult(
        token="t", status_id=5, status_description="TLE",
    )])
    assert _submit()["verdict"] == "Time Limit Exceeded"
    holder["client"] = FakeJudge0([Judge0SubmissionResult(
        token="t", status_id=12, status_description="Other",
        stderr="java.lang.OutOfMemoryError: heap", memory=262_144,
    )])
    assert _submit()["verdict"] == "Memory Limit Exceeded"
    holder["client"] = FakeJudge0(error=Judge0UnavailableError("down"))
    assert _submit()["verdict"] == "Internal Error"
    with sf() as db:
        assert db.scalar(select(func.count()).select_from(CodeSnapshot)) == 7
        assert db.scalar(select(func.count()).select_from(ExecutionResult)) == 7
        last_res = db.scalars(select(ExecutionResult).order_by(ExecutionResult.id.desc())).first()
        assert last_res is not None and last_res.judge0_token is None
def test_submit_validation_guards(
    env: tuple[TestClient, sessionmaker[Session], dict[str, FakeJudge0]],
) -> None:
    client, _sf, _holder = env
    assert client.post(
        "/api/code/submit", json={"slug": "none", "language": "python", "source_code": PY_SRC}
    ).status_code == 404
    assert client.post(
        "/api/code/submit",
        json={"slug": "bracket-stream-validator", "language": "python", "source_code": PY_SRC},
    ).status_code == 422
