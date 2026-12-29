"""Submit pipeline, persistence (code_snapshots + execution_results), and MLE inference."""

import hashlib
from collections.abc import Awaitable, Callable
from typing import Literal

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.execution_models import CodeSnapshot, ExecutionResult
from app.db.models import QuestionVersion, User
from app.execution.harness import (
    HarnessOutputError,
    build_harness,
    map_compiler_errors,
    parse_harness_output,
)
from app.execution.judge0_client import (
    Judge0Client,
    Judge0SubmissionResult,
    Judge0UnavailableError,
)
from app.execution.languages import DEFAULT_EXECUTION_LIMITS, LanguageId, get_language_spec
from app.execution.private_tests import get_private_test_cases
from app.execution.verdicts import (
    ErrorMarker,
    compare_outputs,
    extract_error_markers,
    map_judge0_status,
    to_time_ms,
    truncate_output,
)

MEMORY_LIMIT_KB = 262_144
_MLE_PATTERNS = ("OutOfMemoryError", "MemoryError", "std::bad_alloc")
_OOM_STATUS_IDS = {9, 10}  # SIGKILL / SIGXFSZ / SIGABRT OOM signals on non-Accepted runs

SubmitVerdict = Literal[
    "Accepted",
    "Wrong Answer",
    "Compilation Error",
    "Runtime Error",
    "Time Limit Exceeded",
    "Memory Limit Exceeded",
    "Internal Error",
]


class SubmitResponse(BaseModel):
    snapshot_id: int
    verdict: SubmitVerdict
    passed: int
    total: int
    time_ms: int | None = None
    memory_kb: int | None = None
    compile_error: str | None = None
    error_markers: list[ErrorMarker] = []


def is_memory_limit_exceeded(
    status_id: int, memory_kb: int | None, stderr: str | None
) -> bool:
    """Infer MLE from non-Accepted runs hitting 256 MB, OOM signals, or OOM stderr."""
    if status_id == 3:
        return False
    if memory_kb is not None and memory_kb >= MEMORY_LIMIT_KB:
        return True
    if status_id in _OOM_STATUS_IDS:
        return True
    if stderr and any(pattern in stderr for pattern in _MLE_PATTERNS):
        return True
    return False


def _persist_result(
    db: Session, snapshot: CodeSnapshot, *, verdict: SubmitVerdict, passed: int, total: int,
    time_ms: int | None = None, memory_kb: int | None = None,
    judge0_token: str | None = None, stderr_sanitised: str | None = None,
    compile_error: str | None = None, error_markers: list[ErrorMarker] | None = None,
) -> SubmitResponse:
    db.add(ExecutionResult(
        snapshot_id=snapshot.id, mode="submit", verdict=verdict, passed=passed,
        total=total, time_ms=time_ms, memory_kb=memory_kb,
        judge0_token=judge0_token, stderr_sanitised=stderr_sanitised,
    ))
    db.commit()
    return SubmitResponse(
        snapshot_id=snapshot.id, verdict=verdict, passed=passed, total=total,
        time_ms=time_ms, memory_kb=memory_kb, compile_error=compile_error,
        error_markers=error_markers or [],
    )


async def execute_submit(
    db: Session,
    user: User,
    version: QuestionVersion,
    *,
    language: LanguageId,
    source_code: str,
    client: Judge0Client,
    poll_fn: Callable[
        [Judge0Client, str, Callable[[float], Awaitable[None]]],
        Awaitable[Judge0SubmissionResult | None],
    ],
    sleep_fn: Callable[[float], Awaitable[None]],
) -> SubmitResponse:
    """Persist snapshot, execute private cases via Judge0, and return sanitized summary."""
    private_cases = get_private_test_cases(db, version.id)
    total = len(private_cases)
    digest = hashlib.sha256(source_code.encode("utf-8")).hexdigest()
    snapshot = CodeSnapshot(
        user_id=user.id, version_id=version.id, language=language,
        source=source_code, sha256=digest, reason="submit",
    )
    db.add(snapshot)
    db.flush()

    token: str | None = None
    try:
        spec = get_language_spec(language)
        bundle = build_harness(
            language=language, candidate_code=source_code,
            signature=version.signature, test_inputs=[c.input_json for c in private_cases],
        )
        token = await client.create_submission(
            language_id=spec.judge0_id, source_code=bundle.source_code,
            stdin=bundle.stdin, limits=dict(DEFAULT_EXECUTION_LIMITS),
        )
        result = await poll_fn(client, token, sleep_fn)
    except Judge0UnavailableError:
        return _persist_result(
            db, snapshot, verdict="Internal Error", passed=0, total=total,
            judge0_token=token, stderr_sanitised="Judge0 unavailable",
        )
    except Exception:
        return _persist_result(
            db, snapshot, verdict="Internal Error", passed=0, total=total,
            judge0_token=token, stderr_sanitised="Internal execution error",
        )

    if result is None:
        return _persist_result(
            db, snapshot, verdict="Internal Error", passed=0, total=total,
            judge0_token=token, stderr_sanitised="Execution worker timeout",
        )

    time_ms = to_time_ms(result.time)
    if is_memory_limit_exceeded(result.status_id, result.memory, result.stderr):
        return _persist_result(
            db, snapshot, verdict="Memory Limit Exceeded", passed=0, total=total,
            time_ms=time_ms, memory_kb=result.memory, judge0_token=token,
            stderr_sanitised="Memory Limit Exceeded",
        )

    mapped_verdict = map_judge0_status(result.status_id)
    if mapped_verdict is not None:
        if mapped_verdict == "Compilation Error":
            raw_compile = truncate_output(result.compile_output or result.stderr or "") or ""
            mapped_compile = map_compiler_errors(
                raw_compile, language, bundle.candidate_line_offset, bundle.candidate_line_count
            )
            markers = extract_error_markers(mapped_compile, language)
            return _persist_result(
                db, snapshot, verdict="Compilation Error", passed=0, total=total,
                judge0_token=token, stderr_sanitised=mapped_compile,
                compile_error=mapped_compile, error_markers=markers,
            )
        return _persist_result(
            db, snapshot, verdict=mapped_verdict, passed=0, total=total,
            time_ms=time_ms, memory_kb=result.memory, judge0_token=token,
            stderr_sanitised=mapped_verdict,
        )

    try:
        outputs = parse_harness_output(result.stdout or "", bundle.delimiter, total)
    except HarnessOutputError:
        return _persist_result(
            db, snapshot, verdict="Internal Error", passed=0, total=total,
            time_ms=time_ms, memory_kb=result.memory, judge0_token=token,
            stderr_sanitised="Invalid harness output",
        )

    passed = sum(
        1
        for case, actual in zip(private_cases, outputs, strict=True)
        if compare_outputs(actual, case.expected_json, case.comparator)
    )
    verdict: SubmitVerdict = "Accepted" if passed == total else "Wrong Answer"
    return _persist_result(
        db, snapshot, verdict=verdict, passed=passed, total=total,
        time_ms=time_ms, memory_kb=result.memory, judge0_token=token,
    )
