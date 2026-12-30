"""Phase 2 security gate: canary isolation, exfiltration, and delimiter spoofing."""

import logging
import re
from collections.abc import Generator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.execution_models import ExecutionResult, ReferenceSolution, TestCase
from app.db.models import Base, Question, QuestionVersion, User
from app.db.session import get_db
from app.execution.jobs import JobStore, get_job_store, get_session_factory
from app.execution.judge0_client import Judge0SubmissionResult, Judge0UnavailableError
from app.execution.rate_limit import SlidingWindowLimiter, get_rate_limiter
from app.execution.router import get_judge0_client, get_poll_sleep
from app.main import app

CANARIES = (
    "CANARY_PRIV_INPUT_991",
    "CANARY_PRIV_EXPECTED_882",
    "CANARY_PRIV_CATEGORY_773",
    "CANARY_REF_SOL_664",
    "CANARY_AUTH_TOKEN_555",
)
DEV_HDR = {"X-Dev-User": "dev@codebench.local"}


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_type: JSONB, _compiler: object, **_kw: object) -> str:
    return "JSON"


class _ConfigurableJudge0:
    def __init__(self) -> None:
        self.next_result: Judge0SubmissionResult | None = None
        self.next_error: Exception | None = None
        self.last_source = ""

    async def create_submission(
        self, *, language_id: int, source_code: str, stdin: str = "",
        limits: dict[str, Any] | None = None,
    ) -> str:
        self.last_source = source_code
        if self.next_error:
            raise self.next_error
        return "tok-sec"

    async def get_submission(self, token: str) -> Judge0SubmissionResult:
        if self.next_error:
            raise self.next_error
        assert self.next_result is not None
        delim_match = re.search(r"(__CB_[0-9a-f]+__)", self.last_source)
        delim = delim_match.group(1) if delim_match else "__CB__"
        res = self.next_result.model_copy()
        if res.stdout and "{DELIM}" in res.stdout:
            res.stdout = res.stdout.replace("{DELIM}", delim)
        return res


def _j0_res(status_id: int, desc: str, **kw: Any) -> Judge0SubmissionResult:
    return Judge0SubmissionResult(token="t", status_id=status_id, status_description=desc, **kw)


@pytest.fixture()
def sec_env() -> Generator[tuple[TestClient, _ConfigurableJudge0, sessionmaker[Session]], None, None]:  # noqa: E501
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)  # noqa: E501
    Base.metadata.create_all(engine)
    sl = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    with sl() as db:
        db.add(User(email="dev@codebench.local", role="candidate"))
        q = Question(slug="canary-q", status="published")
        db.add(q)
        db.flush()
        sig = {"name": "solve", "params": [{"name": "s", "type": "String"}], "returns": "String"}
        v = QuestionVersion(
            question_id=q.id, version=1, kind="classic", title="Canary Q", statement="Solve.",
            difficulty="easy", constraints="-", examples=[], signature=sig,
            starter_code={"python": "class Solution:\n    def solve(self, s): return s"},
            limits={"time_ms": 2000, "memory_kb": 262144}, content_hash="h" * 64,
        )
        db.add(v)
        db.flush()
        q.current_version_id = v.id
        db.add_all([
            TestCase(version_id=v.id, visibility="public", ordinal=1, input_json=["pub"], expected_json="pub"),  # noqa: E501
            TestCase(version_id=v.id, visibility="private", ordinal=1, input_json=[CANARIES[0]], expected_json=CANARIES[1], category=CANARIES[2]),  # noqa: E501
            ReferenceSolution(version_id=v.id, language="python", source=f"# {CANARIES[3]}\nclass Solution: pass"),  # noqa: E501
        ])
        db.commit()

    j0 = _ConfigurableJudge0()
    store = JobStore()
    limiter = SlidingWindowLimiter(limits={"run": (50, 60.0), "submit": (50, 60.0)})
    app.dependency_overrides[get_db] = lambda: (yield from _db_gen(sl))
    app.dependency_overrides[get_session_factory] = lambda: sl
    app.dependency_overrides[get_judge0_client] = lambda: j0
    app.dependency_overrides[get_job_store] = lambda: store
    app.dependency_overrides[get_rate_limiter] = lambda: limiter
    app.dependency_overrides[get_poll_sleep] = lambda: (lambda _s: None)
    try:
        with TestClient(app) as client:
            yield client, j0, sl
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)


def _db_gen(sl: sessionmaker[Session]) -> Generator[Session, None, None]:
    with sl() as db:
        yield db

def _assert_no_canaries(blob: str, caplog: pytest.LogCaptureFixture) -> None:
    for canary in CANARIES:
        assert canary not in blob, f"Leaked {canary} in payload"
        assert canary not in caplog.text, f"Leaked {canary} in logs"

def test_canary_isolation_across_catalogue_drafts_and_all_verdicts(
    sec_env: tuple[TestClient, _ConfigurableJudge0, sessionmaker[Session]],
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)
    client, j0, sl = sec_env

    for method, path, body in (
        ("GET", "/api/questions", None),
        ("GET", "/api/questions/canary-q", None),
        ("GET", "/api/questions/canary-q/drafts", None),
        ("PUT", "/api/questions/canary-q/drafts/python", {"code": "x = 1"}),
    ):
        resp = client.request(method, path, json=body, headers=DEV_HDR)
        assert resp.status_code == 200
        _assert_no_canaries(resp.text, caplog)

    verdict_cases: list[tuple[Judge0SubmissionResult | None, Exception | None, str]] = [
        (_j0_res(3, "OK", stdout='{DELIM}:0:"CANARY_PRIV_EXPECTED_882"\n'), None, "Accepted"),
        (_j0_res(3, "OK", stdout='{DELIM}:0:"wrong"\n'), None, "Wrong Answer"),
        (_j0_res(11, "RE", stderr=f"Trace: {CANARIES[0]}"), None, "Runtime Error"),
        (_j0_res(6, "CE", compile_output="SyntaxError line 1"), None, "Compilation Error"),
        (_j0_res(5, "TLE"), None, "Time Limit Exceeded"),
        (_j0_res(9, "SIGKILL", memory=262144), None, "Memory Limit Exceeded"),
        (None, Judge0UnavailableError(f"401 {CANARIES[4]}"), "Internal Error"),
    ]

    payload = {"slug": "canary-q", "language": "python", "source_code": "class Solution:\n    pass"}
    for idx, (res, err, expected_verdict) in enumerate(verdict_cases):
        for mode in ("run", "submit"):
            j0.next_result = (
                _j0_res(3, "OK", stdout='{DELIM}:0:"pub"\n')
                if mode == "run" and expected_verdict == "Accepted"
                else (_j0_res(11, "RE", stderr="Trace: public_err") if mode == "run" and expected_verdict == "Runtime Error" else res)  # noqa: E501
            )
            j0.next_error = err
            r = client.post(
                f"/api/code/{mode}", json=payload, headers={**DEV_HDR, "Idempotency-Key": f"{mode}-{idx}"}  # noqa: E501
            )
            assert r.status_code == 202
            job = client.get(f"/api/code/jobs/{r.json()['job_id']}", headers=DEV_HDR)
            assert job.status_code == 200
            _assert_no_canaries(job.text, caplog)
            if mode == "submit":
                assert job.json()["result"]["verdict"] == expected_verdict

    with sl() as db:
        rows = db.scalars(select(ExecutionResult)).all()
        _assert_no_canaries(" ".join(f"{r.verdict} {r.stderr_sanitised or ''}" for r in rows), caplog)  # noqa: E501

def test_submit_blocks_exfiltration_and_delimiter_spoofing(
    sec_env: tuple[TestClient, _ConfigurableJudge0, sessionmaker[Session]],
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)
    client, j0, _ = sec_env

    # 1. Candidate prints private canary to stdout & stderr
    j0.next_error, j0.next_result = None, _j0_res(
        3, "OK", stdout=f"{CANARIES[0]}\n{{DELIM}}:0:\"wrong\"\n", stderr=f"stderr {CANARIES[1]}"
    )
    body = {"slug": "canary-q", "language": "python", "source_code": "print('leak')"}
    r1 = client.post("/api/code/submit", json=body, headers=DEV_HDR)
    job1 = client.get(f"/api/code/jobs/{r1.json()['job_id']}", headers=DEV_HDR)
    assert job1.json()["result"]["verdict"] == "Wrong Answer"
    _assert_no_canaries(job1.text, caplog)

    # 2. Candidate attempts to spoof a duplicate/forged delimiter line
    j0.next_result = _j0_res(
        3, "OK", stdout='{DELIM}:0:"spoof"\n{DELIM}:0:"CANARY_PRIV_EXPECTED_882"\n'
    )
    r2 = client.post("/api/code/submit", json=body, headers=DEV_HDR)
    job2 = client.get(f"/api/code/jobs/{r2.json()['job_id']}", headers=DEV_HDR)
    assert job2.json()["result"]["verdict"] == "Internal Error"
    _assert_no_canaries(job2.text, caplog)
