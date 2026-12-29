"""Phase 2 execution router exposing POST /api/code/run (public cases only)."""

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.catalogue.drafts import get_current_user
from app.db.models import Question, QuestionVersion, User
from app.db.session import get_db
from app.execution.harness import HarnessOutputError, build_harness, parse_harness_output
from app.execution.judge0_client import (
    Judge0Client,
    Judge0SubmissionResult,
    Judge0UnavailableError,
)
from app.execution.languages import DEFAULT_EXECUTION_LIMITS, LanguageId, get_language_spec
from app.execution.private_tests import get_private_test_cases, get_public_test_cases
from app.execution.submit import SubmitResponse, execute_submit
from app.execution.verdicts import (
    MAX_SOURCE_BYTES,
    CaseResult,
    RunResponse,
    RunVerdict,
    build_error_response,
    compare_outputs,
    map_judge0_status,
    strip_delimiter_lines,
    to_time_ms,
    truncate_output,
)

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


def _internal_error(total: int, message: str) -> RunResponse:
    return RunResponse(verdict="Internal Error", passed=0, total=total, stderr=message)


def _evaluate_cases(
    public_cases: list[Any], outputs: list[Any], stdout: str | None, result: Judge0SubmissionResult
) -> RunResponse:
    case_results: list[CaseResult] = []
    passed = 0
    for case, actual in zip(public_cases, outputs, strict=True):
        ok = compare_outputs(actual, case.expected_json, case.comparator)
        passed += int(ok)
        case_results.append(
            CaseResult(
                ordinal=case.ordinal,
                input=case.input_json,
                expected=case.expected_json,
                actual=actual,
                passed=ok,
                stdout=stdout if case.ordinal == public_cases[0].ordinal else None,
            )
        )
    verdict: RunVerdict = "Accepted" if passed == len(public_cases) else "Wrong Answer"
    return RunResponse(
        verdict=verdict, passed=passed, total=len(public_cases),
        time_ms=to_time_ms(result.time), memory_kb=result.memory,
        cases=case_results, stdout=stdout,
    )


def _resolve_version(db: Session, slug: str) -> QuestionVersion:
    row = db.execute(
        select(Question, QuestionVersion)
        .join(QuestionVersion, Question.current_version_id == QuestionVersion.id)
        .where(Question.slug == slug)
    ).first()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")
    return row[1]


@router.post("/run", response_model=RunResponse)
async def run_code(
    body: RunRequest,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    client: Judge0Client = Depends(get_judge0_client),
    sleep_fn: Callable[[float], Awaitable[None]] = Depends(get_poll_sleep),
) -> RunResponse:
    """Compile and run candidate code against public test cases only."""
    version = _resolve_version(db, body.slug)

    public_cases = get_public_test_cases(db, version.id)
    if not public_cases:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Question has no public test cases configured",
        )

    total = len(public_cases)
    try:
        spec = get_language_spec(body.language)
        bundle = build_harness(
            language=body.language,
            candidate_code=body.source_code,
            signature=version.signature,
            test_inputs=[c.input_json for c in public_cases],
        )
        token = await client.create_submission(
            language_id=spec.judge0_id,
            source_code=bundle.source_code,
            stdin=bundle.stdin,
            limits=dict(DEFAULT_EXECUTION_LIMITS),
        )
        result = await _poll_submission(client, token, sleep_fn)
    except Judge0UnavailableError:
        return _internal_error(total, "Execution service is temporarily unavailable. Please retry.")
    except Exception:
        return _internal_error(total, "Unexpected execution error. Please retry.")

    if result is None:
        return _internal_error(total, "Execution timed out waiting for worker. Please retry.")

    raw_stdout = truncate_output(strip_delimiter_lines(result.stdout, bundle.delimiter))
    raw_stderr = truncate_output(result.stderr)
    mapped_verdict = map_judge0_status(result.status_id)
    if mapped_verdict is not None:
        return build_error_response(
            mapped_verdict, total, body.language, bundle.candidate_line_offset,
            bundle.candidate_line_count, raw_stdout, raw_stderr,
            result.compile_output, to_time_ms(result.time), result.memory,
        )

    try:
        outputs = parse_harness_output(result.stdout or "", bundle.delimiter, total)
    except HarnessOutputError:
        return _internal_error(total, "Execution produced invalid output framing. Please retry.")
    return _evaluate_cases(public_cases, outputs, raw_stdout, result)


@router.post("/submit", response_model=SubmitResponse)
async def submit_code(
    body: RunRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    client: Judge0Client = Depends(get_judge0_client),
    sleep_fn: Callable[[float], Awaitable[None]] = Depends(get_poll_sleep),
) -> SubmitResponse:
    """Persist snapshot and evaluate candidate code against private test cases."""
    version = _resolve_version(db, body.slug)
    if not get_private_test_cases(db, version.id):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Question has no private test cases configured",
        )
    return await execute_submit(
        db, user, version, language=body.language, source_code=body.source_code,
        client=client, poll_fn=_poll_submission, sleep_fn=sleep_fn,
    )
