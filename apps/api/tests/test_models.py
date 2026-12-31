"""Schema tests for Phase 1 catalogue tables and Alembic migration."""

from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy.dialects.postgresql import JSONB

from app.db import execution_models as _execution_models  # noqa: F401
from app.db import interview_models as _interview_models  # noqa: F401
from app.db.models import Base, Draft, QuestionVersion, User
from app.db.session import normalize_database_url

API_DIR = Path(__file__).resolve().parent.parent

REGISTERED_TABLES = {
    "users",
    "companies",
    "roles",
    "questions",
    "question_versions",
    "topics",
    "question_topics",
    "company_questions",
    "question_sources",
    "drafts",
    "test_cases",
    "reference_solutions",
    "code_snapshots",
    "execution_results",
    "company_profiles",
    "interviews",
    "interview_turns",
}

FORBIDDEN_FUTURE_TABLES = {
    "evaluations",
    "evaluation_scores",
    "evidence",
    "problem_specs",
}


def test_only_phase1_tables_registered() -> None:
    registered = set(Base.metadata.tables.keys())
    assert registered == REGISTERED_TABLES
    assert registered.isdisjoint(FORBIDDEN_FUTURE_TABLES)


def test_users_table_is_oauth_ready() -> None:
    cols = User.__table__.columns
    assert cols["password_hash"].nullable is True
    assert cols["oauth_provider"].nullable is True
    assert cols["oauth_sub"].nullable is True
    assert cols["email"].nullable is False


def test_starter_code_is_jsonb_and_drafts_unique() -> None:
    starter_col = QuestionVersion.__table__.columns["starter_code"]
    assert isinstance(starter_col.type, JSONB)

    pk_cols = [col.name for col in Draft.__table__.primary_key.columns]
    assert pk_cols == ["user_id", "question_id", "language"]

    unique_sets = {
        tuple(c.name for c in con.columns)
        for con in Draft.__table__.constraints
        if con.name == "uq_drafts_user_q_lang"
    }
    assert ("user_id", "question_id", "language") in unique_sets


def test_normalize_database_url() -> None:
    assert normalize_database_url("postgresql://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
    assert (
        normalize_database_url("postgresql+psycopg://u:p@h/db")
        == "postgresql+psycopg://u:p@h/db"
    )


def test_alembic_revision_has_upgrade_and_downgrade() -> None:
    cfg = Config(str(API_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(API_DIR / "migrations"))
    script = ScriptDirectory.from_config(cfg)
    revs = list(script.walk_revisions())
    assert len(revs) == 4
    assert {r.revision for r in revs} == {
        "0001_phase1_catalogue",
        "0002_phase2_test_cases",
        "0003_phase2_execution_results",
        "0004_phase3_interviews",
    }
    assert all(callable(r.module.upgrade) and callable(r.module.downgrade) for r in revs)

