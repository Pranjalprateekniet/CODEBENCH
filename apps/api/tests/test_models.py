"""Schema tests for Phase 1 catalogue tables and Alembic migration."""

from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy.dialects.postgresql import JSONB

from app.db.models import Base, Draft, QuestionVersion, User
from app.db.session import normalize_database_url

API_DIR = Path(__file__).resolve().parent.parent

PHASE1_TABLES = {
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
}

FORBIDDEN_FUTURE_TABLES = {
    "test_cases",
    "reference_solutions",
    "code_snapshots",
    "execution_results",
    "interviews",
    "interview_events",
    "interview_messages",
    "hints",
    "evaluations",
    "evaluation_scores",
    "evidence",
    "problem_specs",
}


def test_only_phase1_tables_registered() -> None:
    registered = set(Base.metadata.tables.keys())
    assert registered == PHASE1_TABLES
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
    assert len(revs) == 1
    rev = revs[0]
    assert rev.revision == "0001_phase1_catalogue"
    assert callable(rev.module.upgrade)
    assert callable(rev.module.downgrade)

