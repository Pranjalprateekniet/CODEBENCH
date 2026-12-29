"""Minimal SQLAlchemy 2 engine and session helper."""

from collections.abc import Generator

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


class _DbSettings(BaseSettings):
    database_url: str = "postgresql://codebench:codebench@localhost:5432/codebench"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


def normalize_database_url(url: str) -> str:
    """Use psycopg v3 driver when URL specifies plain postgresql://."""
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


engine = create_engine(normalize_database_url(_DbSettings().database_url), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """Yield a scoped SQLAlchemy session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

