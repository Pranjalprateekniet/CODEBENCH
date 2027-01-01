"""API tests for Phase 1 catalogue endpoints."""

import json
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


def test_list_questions_and_filters(client: TestClient) -> None:
    payloads = [
        json.loads(p.read_text(encoding="utf-8")) for p in sorted(QUESTIONS_DIR.glob("*.json"))
    ]
    assert len(payloads) >= 10

    resp = client.get("/api/questions")
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) == len(payloads)
    assert {"id", "slug", "title", "difficulty", "topics"} == set(items[0].keys())

    easy = client.get("/api/questions", params={"difficulty": "easy"}).json()
    assert len(easy) == sum(1 for p in payloads if p["difficulty"] == "easy")
    assert all(item["difficulty"] == "easy" for item in easy)

    dp = client.get("/api/questions", params={"topic": "dynamic-programming"}).json()
    expected_dp = {p["slug"] for p in payloads if "dynamic-programming" in p.get("topics", [])}
    assert {item["slug"] for item in dp} == expected_dp
    assert {"coin-step-minimum", "edit-distance-cost"} <= expected_dp

    search = client.get("/api/questions", params={"q": "Telemetry"}).json()
    expected_search = {
        p["slug"]
        for p in payloads
        if "telemetry" in p["title"].lower() or "telemetry" in p["slug"].lower()
    }
    assert {item["slug"] for item in search} == expected_search
    assert "longest-unique-telemetry-window" in expected_search


def test_get_question_detail_and_404(client: TestClient) -> None:
    resp = client.get("/api/questions/pair-sum-indices")
    assert resp.status_code == 200
    detail = resp.json()
    assert detail["slug"] == "pair-sum-indices"
    assert set(detail["starter_code"].keys()) == {"java", "python", "cpp"}
    assert len(detail["examples"]) >= 1
    assert "statement_md" in detail and "constraints_md" in detail

    missing = client.get("/api/questions/does-not-exist")
    assert missing.status_code == 404


def test_list_topics_ordered(client: TestClient) -> None:
    resp = client.get("/api/topics")
    assert resp.status_code == 200
    topics = resp.json()
    assert len(topics) >= 10
    names = [t["name"] for t in topics]
    assert names == sorted(names)
    assert all(t["slug"] == t["name"] for t in topics)

