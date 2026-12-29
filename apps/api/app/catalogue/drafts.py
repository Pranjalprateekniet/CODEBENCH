"""Phase 1 dev-gated user dependency and draft persistence endpoints."""

from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Draft, Question, User
from app.db.session import get_db

LanguagePath = Literal["java", "python", "cpp"]

router = APIRouter(tags=["drafts"])


class _AuthSettings(BaseSettings):
    app_env: str = "dev"
    dev_user_email: str = "dev@codebench.local"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class DraftsResponse(BaseModel):
    drafts: dict[str, str]


class DraftPutRequest(BaseModel):
    code: str


class DraftPutResponse(BaseModel):
    language: LanguagePath
    code: str
    updated_at: datetime


def get_current_user(db: Session = Depends(get_db)) -> User:
    """Resolve DEV_USER_EMAIL when APP_ENV=dev; reject all other environments (OD-3)."""
    auth = _AuthSettings()
    if auth.app_env != "dev":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required outside dev environment",
        )
    user = db.scalar(select(User).where(User.email == auth.dev_user_email))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Seeded dev user not found",
        )
    return user


def _get_question_or_404(db: Session, slug: str) -> Question:
    question = db.scalar(select(Question).where(Question.slug == slug))
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")
    return question


@router.get("/questions/{slug}/drafts", response_model=DraftsResponse)
def get_drafts(
    slug: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DraftsResponse:
    """Return saved drafts keyed by language for the current user and question."""
    question = _get_question_or_404(db, slug)
    rows = db.scalars(
        select(Draft).where(Draft.user_id == user.id, Draft.question_id == question.id)
    ).all()
    return DraftsResponse(drafts={row.language: row.source for row in rows})


@router.put("/questions/{slug}/drafts/{language}", response_model=DraftPutResponse)
def put_draft(
    slug: str,
    language: LanguagePath,
    body: DraftPutRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DraftPutResponse:
    """Upsert a code draft for (user_id, question_id, language)."""
    question = _get_question_or_404(db, slug)
    draft = db.get(Draft, (user.id, question.id, language))
    if draft is None:
        draft = Draft(
            user_id=user.id,
            question_id=question.id,
            language=language,
            source=body.code,
        )
        db.add(draft)
    else:
        draft.source = body.code
    db.commit()
    db.refresh(draft)
    return DraftPutResponse(
        language=language,
        code=draft.source,
        updated_at=draft.updated_at,
    )

