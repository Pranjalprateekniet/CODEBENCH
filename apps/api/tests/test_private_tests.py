"""Tests for test_cases, reference_solutions, and private-data isolation."""

import json
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.catalogue.importer import import_directory
from app.db.execution_models import ReferenceSolution, TestCase
from app.db.models import Base, Question
from app.db.session import get_db
from app.execution.private_tests import (
    get_all_test_cases,
    get_private_test_cases,
    get_public_test_cases,
    get_reference_solution,
)
from app.main import app

QUESTIONS_DIR = Path(__file__).resolve().parents[3] / "content" / "questions"


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_type: JSONB, _compiler: object, **_kw: object) -> str:
    return "JSON"


@pytest.fixture()
def db_and_client() -> Generator[tuple[Session, TestClient, int], None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _enable_fk(dbapi_conn: object, _rec: object) -> None:
        dbapi_conn.execute("PRAGMA foreign_keys=ON")  # type: ignore[attr-defined]

    Base.metadata.create_all(engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    with testing_session() as db:
        import_directory(db, QUESTIONS_DIR, dev_user_email="dev@codebench.local", app_env="dev")
        q = db.scalar(select(Question).where(Question.slug == "pair-sum-indices"))
        assert q is not None and q.current_version_id is not None
        vid = q.current_version_id

        db.add_all(
            [
                TestCase(
                    version_id=vid,
                    visibility="public",
                    ordinal=1,
                    input_json=[[2, 7, 11, 15], 9],
                    expected_json=[0, 1],
                    category="basic",
                ),
                TestCase(
                    version_id=vid,
                    visibility="private",
                    ordinal=1,
                    input_json=[[-1000000000, 1000000000], 0],
                    expected_json=[0, 1],
                    category="secret_edge_case",
                ),
                ReferenceSolution(
                    version_id=vid,
                    language="python",
                    source="SECRET_REFERENCE_SOLUTION_MARKER",
                ),
            ]
        )
        db.commit()

    def _override_get_db() -> Generator[Session, None, None]:
        with testing_session() as session:
            yield session

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with testing_session() as db:
            yield db, TestClient(app), vid
    finally:
        app.dependency_overrides.clear()


def test_public_private_and_reference_queries(
    db_and_client: tuple[Session, TestClient, int],
) -> None:
    db, _client, vid = db_and_client
    pub = get_public_test_cases(db, vid)
    priv = get_private_test_cases(db, vid)
    all_cases = get_all_test_cases(db, vid)
    ref = get_reference_solution(db, vid, "python")

    assert len(pub) == 1 and pub[0].visibility == "public"
    assert len(priv) == 1 and priv[0].visibility == "private"
    assert len(all_cases) == 2
    assert ref is not None and ref.source == "SECRET_REFERENCE_SOLUTION_MARKER"
    assert get_reference_solution(db, vid, "java") is None


def test_constraints_reject_invalid_visibility_and_language(
    db_and_client: tuple[Session, TestClient, int],
) -> None:
    db, _client, vid = db_and_client
    db.add(
        TestCase(
            version_id=vid,
            visibility="hidden",
            ordinal=2,
            input_json=[1],
            expected_json=[1],
        )
    )
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()

    db.add(ReferenceSolution(version_id=vid, language="rust", source="fn main() {}"))
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


def test_public_endpoints_never_leak_private_data(
    db_and_client: tuple[Session, TestClient, int],
) -> None:
    _db, client, _vid = db_and_client
    endpoints = [
        "/api/questions",
        "/api/questions/pair-sum-indices",
        "/api/questions/pair-sum-indices/drafts",
    ]
    for path in endpoints:
        body_text = json.dumps(client.get(path).json())
        assert "secret_edge_case" not in body_text
        assert "-1000000000" not in body_text
        assert "SECRET_REFERENCE_SOLUTION_MARKER" not in body_text
