"""API tests for Phase 1 dev-gated draft persistence endpoints."""

from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.catalogue.importer import import_directory
from app.db.models import Base
from app.db.session import get_db
from app.main import app

QUESTIONS_DIR = Path(__file__).resolve().parents[3] / "content" / "questions"


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_type: JSONB, _compiler: object, **_kw: object) -> str:
    return "JSON"


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    testing_session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    with testing_session() as db:
        import_directory(db, QUESTIONS_DIR, dev_user_email="dev@codebench.local", app_env="dev")

    def _override_get_db() -> Generator[Session, None, None]:
        with testing_session() as db:
            yield db

    app.dependency_overrides[get_db] = _override_get_db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_get_empty_drafts_and_unknown_slug(client: TestClient) -> None:
    empty = client.get("/api/questions/pair-sum-indices/drafts")
    assert empty.status_code == 200
    assert empty.json() == {"drafts": {}}

    missing = client.get("/api/questions/unknown-slug/drafts")
    assert missing.status_code == 404


def test_put_upsert_and_language_isolation(client: TestClient) -> None:
    create_java = client.put(
        "/api/questions/pair-sum-indices/drafts/java",
        json={"code": "// java v1"},
    )
    assert create_java.status_code == 200
    assert create_java.json()["language"] == "java"
    assert create_java.json()["code"] == "// java v1"
    assert "updated_at" in create_java.json()

    update_java = client.put(
        "/api/questions/pair-sum-indices/drafts/java",
        json={"code": "// java v2"},
    )
    assert update_java.status_code == 200
    assert update_java.json()["code"] == "// java v2"

    create_py = client.put(
        "/api/questions/pair-sum-indices/drafts/python",
        json={"code": "# py v1"},
    )
    assert create_py.status_code == 200

    fetched = client.get("/api/questions/pair-sum-indices/drafts")
    assert fetched.status_code == 200
    assert fetched.json() == {
        "drafts": {
            "java": "// java v2",
            "python": "# py v1",
        }
    }


def test_put_invalid_language_and_unknown_slug(client: TestClient) -> None:
    bad_lang = client.put(
        "/api/questions/pair-sum-indices/drafts/rust",
        json={"code": "fn main() {}"},
    )
    assert bad_lang.status_code == 422

    missing = client.put(
        "/api/questions/unknown-slug/drafts/cpp",
        json={"code": "// cpp"},
    )
    assert missing.status_code == 404


def test_drafts_rejected_outside_dev_env(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("APP_ENV", "prod")
    resp_get = client.get("/api/questions/pair-sum-indices/drafts")
    assert resp_get.status_code == 401

    resp_put = client.put(
        "/api/questions/pair-sum-indices/drafts/java",
        json={"code": "// blocked"},
    )
    assert resp_put.status_code == 401

