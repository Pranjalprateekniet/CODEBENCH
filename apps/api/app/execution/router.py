"""Phase 2 execution router: async run/submit jobs and polling endpoint."""

import asyncio
from collections.abc import Awaitable, Callable

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.catalogue.drafts import get_current_user
from app.db.models import Question, QuestionVersion, User
from app.db.session import get_db
from app.execution.jobs import (
    JobAcceptedResponse,
    JobStatusResponse,
    JobStore,
    enqueue_with_guards,
    get_job_store,
    get_session_factory,
)
from app.execution.judge0_client import Judge0Client, Judge0SubmissionResult
from app.execution.languages import LanguageId
from app.execution.private_tests import get_private_test_cases, get_public_test_cases
from app.execution.rate_limit import SlidingWindowLimiter, get_rate_limiter
from app.execution.run import execute_run
from app.execution.submit import execute_submit
from app.execution.verdicts import MAX_SOURCE_BYTES

router = APIRouter(prefix="/code", tags=["execution"])
MAX_POLL_ATTEMPTS = 60


class RunRequest(BaseModel):
    slug: str
    language: LanguageId
    source_code: str

    @field_validator("source_code")
    @classmethod
    def validate_source_code(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("source_code must not be empty")
        if len(value.encode("utf-8")) > MAX_SOURCE_BYTES:
            raise ValueError("source_code exceeds 64 KB limit")
        return value


def get_judge0_client() -> Judge0Client:
    return Judge0Client()


def get_poll_sleep() -> Callable[[float], Awaitable[None]]:
    return asyncio.sleep


async def _poll_submission(
    client: Judge0Client,
    token: str,
    sleep_fn: Callable[[float], Awaitable[None]],
    interval_sec: float = 0.15,
) -> Judge0SubmissionResult | None:
    for _ in range(MAX_POLL_ATTEMPTS):
        result = await client.get_submission(token)
        if result.status_id not in (1, 2):
            return result
        await sleep_fn(interval_sec)
    return None


def _resolve_version(db: Session, slug: str) -> QuestionVersion:
    row = db.execute(
        select(Question, QuestionVersion)
        .join(QuestionVersion, Question.current_version_id == QuestionVersion.id)
        .where(Question.slug == slug)
    ).first()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")
    return row[1]


@router.post("/run", response_model=JobAcceptedResponse, status_code=status.HTTP_202_ACCEPTED)
async def run_code(
    body: RunRequest,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    client: Judge0Client = Depends(get_judge0_client),
    sleep_fn: Callable[[float], Awaitable[None]] = Depends(get_poll_sleep),
    store: JobStore = Depends(get_job_store),
    limiter: SlidingWindowLimiter = Depends(get_rate_limiter),
    session_factory: sessionmaker[Session] = Depends(get_session_factory),
) -> JobAcceptedResponse:
    """Enqueue an async public-case run job."""
    version = _resolve_version(db, body.slug)
    if not get_public_test_cases(db, version.id):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Question has no public test cases configured",
        )

    async def _worker(bg_db: Session) -> BaseModel:
        bg_version = bg_db.get(QuestionVersion, version.id)
        cases = get_public_test_cases(bg_db, version.id)
        return await execute_run(
            bg_version or version, cases, language=body.language,
            source_code=body.source_code, client=client,
            poll_fn=_poll_submission, sleep_fn=sleep_fn,
        )

    return enqueue_with_guards(
        mode="run", user_id=user.id, idempotency_key=idempotency_key,
        store=store, limiter=limiter, session_factory=session_factory, worker=_worker,
    )


@router.post("/submit", response_model=JobAcceptedResponse, status_code=status.HTTP_202_ACCEPTED)
async def submit_code(
    body: RunRequest,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    client: Judge0Client = Depends(get_judge0_client),
    sleep_fn: Callable[[float], Awaitable[None]] = Depends(get_poll_sleep),
    store: JobStore = Depends(get_job_store),
    limiter: SlidingWindowLimiter = Depends(get_rate_limiter),
    session_factory: sessionmaker[Session] = Depends(get_session_factory),
) -> JobAcceptedResponse:
    """Enqueue an async private-suite submit job."""
    version = _resolve_version(db, body.slug)
    if not get_private_test_cases(db, version.id):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Question has no private test cases configured",
        )

    async def _worker(bg_db: Session) -> BaseModel:
        bg_user = bg_db.get(User, user.id) or user
        bg_version = bg_db.get(QuestionVersion, version.id) or version
        return await execute_submit(
            bg_db, bg_user, bg_version, language=body.language,
            source_code=body.source_code, client=client,
            poll_fn=_poll_submission, sleep_fn=sleep_fn,
        )

    return enqueue_with_guards(
        mode="submit", user_id=user.id, idempotency_key=idempotency_key,
        store=store, limiter=limiter, session_factory=session_factory, worker=_worker,
    )


@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
def get_job_status(
    job_id: str,
    user: User = Depends(get_current_user),
    store: JobStore = Depends(get_job_store),
) -> JobStatusResponse:
    """Poll job status; returns 404 if missing or owned by another user."""
    job = store.get_for_user(job_id, user.id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return JobStatusResponse(
        job_id=job.job_id, status=job.status, mode=job.mode,
        result=job.result, error=job.error,
    )
