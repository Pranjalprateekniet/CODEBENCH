"""Minimal FastAPI entrypoint for CodeBench Phase 1."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.catalogue.drafts import router as drafts_router
from app.catalogue.router import router as catalogue_router
from app.execution.router import router as execution_router
from app.interview.router import router as interview_router
from app.interview.voice_router import router as interview_voice_router


class Settings(BaseSettings):
    app_env: str = "dev"
    database_url: str = "postgresql://codebench:codebench@localhost:5432/codebench"
    dev_user_email: str = "dev@codebench.local"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

app = FastAPI(title="CodeBench API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(catalogue_router, prefix="/api")
app.include_router(drafts_router, prefix="/api")
app.include_router(execution_router, prefix="/api")
app.include_router(interview_router, prefix="/api")
app.include_router(interview_voice_router, prefix="/api")


@app.get("/health")
def health() -> dict[str, str]:
    """Return service health and current environment."""
    return {"status": "ok", "env": settings.app_env}

