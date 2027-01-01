"""Tests for Question JSON validation and idempotent catalogue importing."""

import copy
import json
from pathlib import Path

import pytest
from pydantic import ValidationError
from sqlalchemy import create_engine, func, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session

from app.catalogue.importer import ensure_dev_user, import_directory
from app.catalogue.schema import QuestionPayload, load_question_file
from app.db.models import (
    Base,
    Question,
    QuestionSource,
    QuestionVersion,
    User,
)

QUESTIONS_DIR = Path(__file__).resolve().parents[3] / "content" / "questions"
SAMPLE_FILE = QUESTIONS_DIR / "pair-sum-indices.json"


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_type: JSONB, _compiler: object, **_kw: object) -> str:
    return "JSON"


def _make_memory_session() -> Session:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(engine)


def test_all_seed_questions_valid_and_unique() -> None:
    files = sorted(QUESTIONS_DIR.glob("*.json"))
    assert len(files) >= 10
    payloads = [load_question_file(path) for path in files]
    slugs = [p.slug for p in payloads]
    assert len(slugs) == len(set(slugs))


def test_sample_question_file_validates() -> None:
    payload = load_question_file(SAMPLE_FILE)
    assert payload.slug == "pair-sum-indices"
    assert payload.difficulty == "easy"
    assert set(payload.starter_code.keys()) == {"java", "python", "cpp"}


def test_invalid_question_missing_language_rejected() -> None:
    raw = json.loads(SAMPLE_FILE.read_text(encoding="utf-8"))
    del raw["starter_code"]["cpp"]
    with pytest.raises(ValidationError, match="cpp"):
        QuestionPayload.model_validate(raw)


def test_invalid_question_bad_difficulty_and_slug_rejected() -> None:
    raw = json.loads(SAMPLE_FILE.read_text(encoding="utf-8"))
    bad_diff = copy.deepcopy(raw)
    bad_diff["difficulty"] = "extreme"
    with pytest.raises(ValidationError):
        QuestionPayload.model_validate(bad_diff)

    bad_slug = copy.deepcopy(raw)
    bad_slug["slug"] = "Invalid Slug!"
    with pytest.raises(ValidationError):
        QuestionPayload.model_validate(bad_slug)


def test_importer_is_idempotent_and_gates_dev_user() -> None:
    expected_count = len(list(QUESTIONS_DIR.glob("*.json")))
    assert expected_count >= 10
    with _make_memory_session() as db:
        first = import_directory(
            db, QUESTIONS_DIR, dev_user_email="dev@codebench.local", app_env="dev"
        )
        assert first.questions_created == expected_count
        assert first.versions_created == expected_count
        assert first.topics_created >= 10
        assert first.links_created >= 10
        assert first.sources_created == 1
        assert first.dev_user_created == 1

        second = import_directory(
            db, QUESTIONS_DIR, dev_user_email="dev@codebench.local", app_env="dev"
        )
        assert second.questions_created == 0
        assert second.versions_created == 0
        assert second.topics_created == 0
        assert second.links_created == 0
        assert second.sources_created == 0
        assert second.dev_user_created == 0

        assert db.scalar(select(func.count()).select_from(Question)) == expected_count
        assert db.scalar(select(func.count()).select_from(QuestionVersion)) == expected_count
        assert db.scalar(select(func.count()).select_from(QuestionSource)) == 1
        assert db.scalar(select(func.count()).select_from(User)) == 1


def test_dev_user_not_seeded_outside_dev() -> None:
    with _make_memory_session() as db:
        created = ensure_dev_user(db, "dev@codebench.local", app_env="prod")
        assert created is False
        assert db.scalar(select(func.count()).select_from(User)) == 0

