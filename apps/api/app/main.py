"""Minimal FastAPI entrypoint for CodeBench Phase 1."""

from fastapi import FastAPI
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "dev"
    database_url: str = "postgresql://codebench:codebench@localhost:5432/codebench"
    dev_user_email: str = "dev@codebench.local"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
app = FastAPI(title="CodeBench API", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    """Return service health and current environment."""
    return {"status": "ok", "env": settings.app_env}

