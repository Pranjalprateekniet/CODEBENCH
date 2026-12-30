"""In-memory async job store, idempotency deduplication, and deadline runner."""

import asyncio
import secrets
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

from fastapi import HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session, sessionmaker

from app.db.session import SessionLocal
from app.execution.rate_limit import ExecutionMode, SlidingWindowLimiter

JobStatus = Literal["queued", "running", "completed", "failed"]
MAX_STORED_JOBS = 500
DEFAULT_JOB_DEADLINE_SEC = 30.0
MAX_IDEMPOTENCY_LEN = 128


class JobAcceptedResponse(BaseModel):
    job_id: str
    status: JobStatus
    mode: ExecutionMode


class JobStatusResponse(BaseModel):
    job_id: str
    status: JobStatus
    mode: ExecutionMode
    result: dict[str, Any] | None = None
    error: str | None = None


@dataclass
class ExecutionJob:
    job_id: str
    user_id: int
    mode: ExecutionMode
    status: JobStatus = "queued"
    idempotency_key: str | None = None
    result: dict[str, Any] | None = None
    error: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class JobStore:
    """Bounded in-memory execution job registry for single-worker Phase 2."""

    def __init__(
        self, max_jobs: int = MAX_STORED_JOBS, deadline_sec: float = DEFAULT_JOB_DEADLINE_SEC
    ) -> None:
        self._max_jobs = max_jobs
        self._deadline_sec = deadline_sec
        self._jobs: dict[str, ExecutionJob] = {}
        self._idempotency: dict[tuple[int, ExecutionMode, str], str] = {}
        self._tasks: set[asyncio.Task[None]] = set()

    def get_idempotent(
        self, user_id: int, mode: ExecutionMode, key: str | None
    ) -> ExecutionJob | None:
        if not key:
            return None
        job_id = self._idempotency.get((user_id, mode, key))
        return self._jobs.get(job_id) if job_id else None

    def get_for_user(self, job_id: str, user_id: int) -> ExecutionJob | None:
        job = self._jobs.get(job_id)
        if job is None or job.user_id != user_id:
            return None
        return job

    def _evict_if_needed(self) -> None:
        if len(self._jobs) < self._max_jobs:
            return
        for jid, job in list(self._jobs.items()):
            if job.status in ("completed", "failed"):
                self._jobs.pop(jid, None)
                if job.idempotency_key:
                    self._idempotency.pop((job.user_id, job.mode, job.idempotency_key), None)
                if len(self._jobs) < self._max_jobs:
                    break

    def enqueue(
        self,
        *,
        user_id: int,
        mode: ExecutionMode,
        idempotency_key: str | None,
        session_factory: sessionmaker[Session],
        worker: Callable[[Session], Awaitable[BaseModel]],
    ) -> ExecutionJob:
        self._evict_if_needed()
        job = ExecutionJob(
            job_id=secrets.token_urlsafe(16),
            user_id=user_id,
            mode=mode,
            idempotency_key=idempotency_key,
        )
        self._jobs[job.job_id] = job
        if idempotency_key:
            self._idempotency[(user_id, mode, idempotency_key)] = job.job_id
        task = asyncio.create_task(self._run_job(job, session_factory, worker))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
        return job

    async def _run_job(
        self,
        job: ExecutionJob,
        session_factory: sessionmaker[Session],
        worker: Callable[[Session], Awaitable[BaseModel]],
    ) -> None:
        job.status = "running"
        job.updated_at = datetime.now(timezone.utc)
        db = session_factory()
        try:
            res = await asyncio.wait_for(worker(db), timeout=self._deadline_sec)
            job.result = res.model_dump(mode="json")
            job.status = "completed"
        except TimeoutError:
            job.status = "failed"
            job.error = "Execution timed out. Please retry."
        except Exception:
            job.status = "failed"
            job.error = "Internal execution error. Please retry."
        finally:
            db.close()
            job.updated_at = datetime.now(timezone.utc)


_default_store = JobStore()


def get_job_store() -> JobStore:
    """Dependency returning the process-wide JobStore."""
    return _default_store


def get_session_factory() -> sessionmaker[Session]:
    """Dependency returning the SQLAlchemy sessionmaker for background jobs."""
    return SessionLocal


def normalize_idempotency_key(raw: str | None) -> str | None:
    if raw is None or not raw.strip():
        return None
    cleaned = raw.strip()
    if len(cleaned) > MAX_IDEMPOTENCY_LEN:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Idempotency-Key exceeds 128 characters",
        )
    return cleaned


def enqueue_with_guards(
    *,
    mode: ExecutionMode,
    user_id: int,
    idempotency_key: str | None,
    store: JobStore,
    limiter: SlidingWindowLimiter,
    session_factory: sessionmaker[Session],
    worker: Callable[[Session], Awaitable[BaseModel]],
) -> JobAcceptedResponse:
    """Apply idempotency replay + rate-limit check, then enqueue background job."""
    key = normalize_idempotency_key(idempotency_key)
    existing = store.get_idempotent(user_id, mode, key)
    if existing is not None:
        return JobAcceptedResponse(job_id=existing.job_id, status=existing.status, mode=mode)
    retry_after = limiter.check_and_record(user_id, mode)
    if retry_after is not None:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(retry_after)},
        )
    job = store.enqueue(
        user_id=user_id, mode=mode, idempotency_key=key,
        session_factory=session_factory, worker=worker,
    )
    return JobAcceptedResponse(job_id=job.job_id, status=job.status, mode=mode)
