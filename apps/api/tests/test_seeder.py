"""Tests for all 10 content/test_suites bundles, idempotent seeder, and API isolation."""

import re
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
from app.db.execution_models import ReferenceSolution, TestCase
from app.db.models import Base
from app.db.session import get_db
from app.execution.jobs import JobStore, get_job_store, get_session_factory
from app.execution.judge0_client import Judge0SubmissionResult
from app.execution.rate_limit import SlidingWindowLimiter, get_rate_limiter
from app.execution.router import get_judge0_client, get_poll_sleep
from app.execution.seeder import seed_directory
from app.execution.suite_schema import load_suite_file
from app.execution.validator import validate_bundle
from app.main import app

ROOT_DIR = Path(__file__).resolve().parents[3]
QUESTIONS_DIR = ROOT_DIR / "content" / "questions"
SUITES_DIR = ROOT_DIR / "content" / "test_suites"


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_type: JSONB, _compiler: object, **_kw: object) -> str:
    return "JSON"


class _FakeJudge0:
    def __init__(self) -> None:
        self.last_source = ""

    async def create_submission(
        self, *, language_id: int, source_code: str, stdin: str = "",
        limits: dict[str, Any] | None = None,
    ) -> str:
        self.last_source = source_code
        return "tok-seed"

    async def get_submission(self, token: str) -> Judge0SubmissionResult:
        match = re.search(r"(__CB_[0-9a-f]+__)", self.last_source)
        delim = match.group(1) if match else "__CB__"
        return Judge0SubmissionResult(
            token=token, status_id=3, status_description="Accepted",
            stdout=f"{delim}:0:[0,1]\n", time="0.01", memory=1024,
        )


@pytest.fixture()
def seeded_env() -> Generator[tuple[TestClient, sessionmaker[Session]], None, None]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    with session_local() as db:
        import_directory(db, QUESTIONS_DIR, dev_user_email="dev@codebench.local", app_env="dev")
        seed_directory(db, SUITES_DIR, validate=False)

    def _override_db() -> Generator[Session, None, None]:
        with session_local() as db:
            yield db

    fake_j0 = _FakeJudge0()
    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides[get_session_factory] = lambda: session_local
    app.dependency_overrides[get_judge0_client] = lambda: fake_j0
    app.dependency_overrides[get_job_store] = lambda: JobStore()
    app.dependency_overrides[get_rate_limiter] = lambda: SlidingWindowLimiter()
    app.dependency_overrides[get_poll_sleep] = lambda: (lambda _sec: None)
    try:
        with TestClient(app) as client:
            yield client, session_local
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)


def test_all_question_suites_pass_publish_gate() -> None:
    question_slugs = {p.stem for p in QUESTIONS_DIR.glob("*.json")}
    suite_files = sorted(SUITES_DIR.glob("*.json"))
    assert len(question_slugs) >= 10
    assert {p.stem for p in suite_files} == question_slugs

    for path in suite_files:
        bundle = load_suite_file(path)
        report = validate_bundle(bundle, timeout_sec=2.0)
        assert report.passed, f"{bundle.slug} failed: {report.errors}"


def test_seeder_is_idempotent_on_double_run() -> None:
    expected_count = len(list(SUITES_DIR.glob("*.json")))
    assert expected_count >= 10
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    with session_local() as db:
        import_directory(db, QUESTIONS_DIR)
        first = seed_directory(db, SUITES_DIR, validate=False)
        second = seed_directory(db, SUITES_DIR, validate=False)
        tc_count = db.scalar(select(func.count(TestCase.id)))
        ref_count = db.scalar(select(func.count(ReferenceSolution.id)))

    assert first.suites_processed == expected_count
    assert second.suites_processed == expected_count
    assert tc_count == first.test_cases_written
    assert ref_count == expected_count * 3  # expected_count questions x 3 languages
    Base.metadata.drop_all(engine)


def test_public_api_leaks_zero_private_data_and_run_submit_resolve(
    seeded_env: tuple[TestClient, sessionmaker[Session]],
) -> None:
    client, session_local = seeded_env
    with session_local() as db:
        private_rows = db.scalars(
            select(TestCase).where(TestCase.visibility == "private")
        ).all()
        assert len(private_rows) >= 100

    detail = client.get("/api/questions/pair-sum-indices")
    assert detail.status_code == 200
    body_text = detail.text
    assert "reference_solutions" not in body_text
    assert "anti_hardcode" not in body_text
    assert "116" not in body_text  # private expected value from pair-sum-indices

    run_resp = client.post(
        "/api/code/run",
        json={
            "slug": "pair-sum-indices",
            "language": "python",
            "source_code": "class Solution:\n    pass",
        },
        headers={"X-Dev-User": "dev@codebench.local"},
    )
    assert run_resp.status_code == 202

    submit_resp = client.post(
        "/api/code/submit",
        json={
            "slug": "pair-sum-indices",
            "language": "python",
            "source_code": "class Solution:\n    pass",
        },
        headers={"X-Dev-User": "dev@codebench.local"},
    )
    assert submit_resp.status_code == 202

