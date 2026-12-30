"""API tests for POST /api/code/run with mocked Judge0Client."""

import json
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
from app.db.models import Base, Question
from app.db.session import get_db
from app.execution.jobs import JobStore, get_job_store, get_session_factory
from app.execution.judge0_client import Judge0SubmissionResult, Judge0UnavailableError
from app.execution.rate_limit import SlidingWindowLimiter, get_rate_limiter
from app.execution.router import get_judge0_client, get_poll_sleep
from app.execution.verdicts import compare_outputs
from app.main import app

QUESTIONS_DIR = Path(__file__).resolve().parents[3] / "content" / "questions"
PY_SRC = "class Solution:\n    pass\n"
JAVA_SRC = "class Solution {\n  int x\n}"


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_type: JSONB, _compiler: object, **_kw: object) -> str:
    return "JSON"


class FakeJudge0:
    def __init__(
        self, results: list[Judge0SubmissionResult] | None = None, error: Exception | None = None
    ) -> None:
        self.results = list(results or [])
        self.error = error
        self.last_source = ""
        self.last_stdin = ""

    async def create_submission(
        self, *, language_id: int, source_code: str, stdin: str = "",
        limits: dict[str, Any] | None = None,
    ) -> str:
        if self.error:
            raise self.error
        self.last_source, self.last_stdin = source_code, stdin
        return "tok-test"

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
def env() -> Generator[tuple[TestClient, dict[str, FakeJudge0]], None, None]:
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
            TestCase(version_id=q.current_version_id, visibility="public", ordinal=2,
                     input_json=[[3, 2, 4], 6], expected_json=[1, 2]),
            TestCase(version_id=q.current_version_id, visibility="private", ordinal=1,
                     input_json=[[999999, 1], 1000000], expected_json=[0, 1],
                     category="secret_private"),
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
            yield client, holder
    finally:
        app.dependency_overrides.clear()

def _run_and_poll(client: TestClient, lang: str, src: str) -> dict[str, Any]:
    acc = client.post(
        "/api/code/run", json={"slug": "pair-sum-indices", "language": lang, "source_code": src}
    )
    assert acc.status_code == 202
    job_id = acc.json()["job_id"]
    job = client.get(f"/api/code/jobs/{job_id}").json()
    for _ in range(20):
        if job["status"] in ("completed", "failed"):
            break
        job = client.get(f"/api/code/jobs/{job_id}").json()
    assert job["status"] == "completed"
    return job["result"]


def test_comparators() -> None:
    assert compare_outputs([1, 0], [0, 1], "unordered") is True
    assert compare_outputs([1.0000001], [1.0], "float_tolerance") is True
    assert compare_outputs(True, 1, "exact") is False

def test_run_accepted_and_no_private_leak(env: tuple[TestClient, dict[str, FakeJudge0]]) -> None:
    client, holder = env
    class AcceptedFake(FakeJudge0):
        async def get_submission(self, token: str) -> Judge0SubmissionResult:
            d = _extract_delim(self.last_source)
            return Judge0SubmissionResult(
                token=token, status_id=3, status_description="Accepted",
                stdout=f"debug\n{d}:0:[0, 1]\n{d}:1:[1, 2]\n", time="0.02", memory=1024,
            )
    fake = AcceptedFake()
    holder["client"] = fake
    body = _run_and_poll(client, "python", PY_SRC)
    assert body["verdict"] == "Accepted"
    assert body["passed"] == 2 and body["total"] == 2 and body["stdout"] == "debug"
    assert "__CB_" not in json.dumps(body)
    assert "999999" not in fake.last_stdin and "999999" not in json.dumps(body)

def test_run_wrong_answer_and_errors(env: tuple[TestClient, dict[str, FakeJudge0]]) -> None:
    client, holder = env
    class WrongFake(FakeJudge0):
        async def get_submission(self, token: str) -> Judge0SubmissionResult:
            d = _extract_delim(self.last_source)
            return Judge0SubmissionResult(
                token=token, status_id=3, status_description="Accepted",
                stdout=f"{d}:0:[0, 1]\n{d}:1:[0, 0]\n",
            )
    def _run(lang: str = "python", src: str = PY_SRC) -> dict[str, Any]:
        return _run_and_poll(client, lang, src)

    holder["client"] = WrongFake()
    wa = _run()
    assert wa["verdict"] == "Wrong Answer" and wa["passed"] == 1 and wa["total"] == 2

    holder["client"] = FakeJudge0([Judge0SubmissionResult(
        token="t", status_id=6, status_description="CE",
        compile_output="Main.java:10: error: ';' expected",
    )])
    ce = _run("java", JAVA_SRC)
    assert ce["verdict"] == "Compilation Error" and ce["markers"][0]["line"] >= 1
    holder["client"] = FakeJudge0([Judge0SubmissionResult(
        token="t", status_id=11, status_description="RE",
        stderr='File "main.py", line 48\nZeroDivisionError: division by zero',
    )])
    re_b = _run()
    assert re_b["verdict"] == "Runtime Error" and "ZeroDivisionError" in re_b["stderr"]
    holder["client"] = FakeJudge0([Judge0SubmissionResult(
        token="t", status_id=5, status_description="TLE",
    )])
    assert _run()["verdict"] == "Time Limit Exceeded"
    holder["client"] = FakeJudge0(error=Judge0UnavailableError("down"))
    ie = _run()
    assert ie["verdict"] == "Internal Error" and "temporarily unavailable" in ie["stderr"]


def test_run_validation_and_zero_public_cases(
    env: tuple[TestClient, dict[str, FakeJudge0]], monkeypatch: pytest.MonkeyPatch
) -> None:
    client, _holder = env
    def post(slug: str, lang: str = "python", src: str = "x") -> int:
        return client.post(
            "/api/code/run", json={"slug": slug, "language": lang, "source_code": src}
        ).status_code
    assert post("none") == 404
    assert post("pair-sum-indices", lang="rust") == 422
    assert post("pair-sum-indices", src="a" * 65_537) == 422
    assert post("bracket-stream-validator", src=PY_SRC) == 422
    monkeypatch.setenv("APP_ENV", "prod")
    assert post("pair-sum-indices") == 401
