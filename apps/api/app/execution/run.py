"""Public test-case execution helper for POST /api/code/run."""

from collections.abc import Awaitable, Callable
from typing import Any

from app.db.models import QuestionVersion
from app.execution.harness import HarnessOutputError, build_harness, parse_harness_output
from app.execution.judge0_client import (
    Judge0Client,
    Judge0SubmissionResult,
    Judge0UnavailableError,
)
from app.execution.languages import DEFAULT_EXECUTION_LIMITS, LanguageId, get_language_spec
from app.execution.verdicts import (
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
                ordinal=case.ordinal, input=case.input_json, expected=case.expected_json,
                actual=actual, passed=ok,
                stdout=stdout if case.ordinal == public_cases[0].ordinal else None,
            )
        )
    verdict: RunVerdict = "Accepted" if passed == len(public_cases) else "Wrong Answer"
    return RunResponse(
        verdict=verdict, passed=passed, total=len(public_cases),
        time_ms=to_time_ms(result.time), memory_kb=result.memory,
        cases=case_results, stdout=stdout,
    )


async def execute_run(
    version: QuestionVersion,
    public_cases: list[Any],
    *,
    language: LanguageId,
    source_code: str,
    client: Judge0Client,
    poll_fn: Callable[
        [Judge0Client, str, Callable[[float], Awaitable[None]]],
        Awaitable[Judge0SubmissionResult | None],
    ],
    sleep_fn: Callable[[float], Awaitable[None]],
) -> RunResponse:
    """Compile and run candidate code against public test cases only."""
    total = len(public_cases)
    try:
        spec = get_language_spec(language)
        bundle = build_harness(
            language=language, candidate_code=source_code,
            signature=version.signature, test_inputs=[c.input_json for c in public_cases],
        )
        token = await client.create_submission(
            language_id=spec.judge0_id, source_code=bundle.source_code,
            stdin=bundle.stdin, limits=dict(DEFAULT_EXECUTION_LIMITS),
        )
        result = await poll_fn(client, token, sleep_fn)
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
            mapped_verdict, total, language, bundle.candidate_line_offset,
            bundle.candidate_line_count, raw_stdout, raw_stderr,
            result.compile_output, to_time_ms(result.time), result.memory,
        )

    try:
        outputs = parse_harness_output(result.stdout or "", bundle.delimiter, total)
    except HarnessOutputError:
        return _internal_error(total, "Execution produced invalid output framing. Please retry.")
    return _evaluate_cases(public_cases, outputs, raw_stdout, result)

