"""Verdict mapping, comparators, output truncation, and error marker parsing."""

import json
import math
import re
from typing import Any, Literal

from pydantic import BaseModel

from app.execution.harness import map_compiler_errors

MAX_SOURCE_BYTES = 65_536
MAX_OUTPUT_CHARS = 65_536

RunVerdict = Literal[
    "Accepted",
    "Wrong Answer",
    "Compilation Error",
    "Runtime Error",
    "Time Limit Exceeded",
    "Internal Error",
]


class ErrorMarker(BaseModel):
    line: int
    message: str


def truncate_output(text: str | None, limit: int = MAX_OUTPUT_CHARS) -> str | None:
    """Truncate untrusted stdout/stderr to a safe display limit."""
    if text is None:
        return None
    if len(text) <= limit:
        return text
    return f"{text[:limit]}\n...[truncated]"


def strip_delimiter_lines(stdout: str | None, delimiter: str) -> str | None:
    """Remove internal harness delimiter lines before returning stdout to the UI."""
    if stdout is None:
        return None
    prefix = f"{delimiter}:"
    kept = [line for line in stdout.splitlines() if not line.startswith(prefix)]
    return "\n".join(kept) if kept else None


def _exact_equal(actual: Any, expected: Any) -> bool:
    if isinstance(actual, bool) != isinstance(expected, bool):
        return False
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(
            _exact_equal(a, b) for a, b in zip(actual, expected, strict=True)
        )
    if isinstance(actual, dict) and isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(
            _exact_equal(actual[k], expected[k]) for k in actual
        )
    return actual == expected


def _float_equal(actual: Any, expected: Any, tol: float = 1e-6) -> bool:
    if isinstance(actual, bool) or isinstance(expected, bool):
        return isinstance(actual, bool) == isinstance(expected, bool) and actual == expected
    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        return math.isclose(float(actual), float(expected), rel_tol=tol, abs_tol=tol)
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(
            _float_equal(a, b, tol) for a, b in zip(actual, expected, strict=True)
        )
    return _exact_equal(actual, expected)


def compare_outputs(actual: Any, expected: Any, comparator: str = "exact") -> bool:
    """Compare candidate output against expected using exact, unordered, or float tolerance."""
    if comparator == "unordered":
        if isinstance(actual, list) and isinstance(expected, list):
            if len(actual) != len(expected):
                return False
            key = lambda item: json.dumps(item, sort_keys=True, separators=(",", ":"))  # noqa: E731
            return sorted(key(a) for a in actual) == sorted(key(b) for b in expected)
        return _exact_equal(actual, expected)
    if comparator == "float_tolerance":
        return _float_equal(actual, expected)
    return _exact_equal(actual, expected)


def map_judge0_status(status_id: int) -> RunVerdict | None:
    """Map Judge0 status ID to verdict; return None when status is Accepted (3)."""
    if status_id == 3:
        return None
    if status_id == 4:
        return "Wrong Answer"
    if status_id == 5:
        return "Time Limit Exceeded"
    if status_id == 6:
        return "Compilation Error"
    if 7 <= status_id <= 12:
        return "Runtime Error"
    return "Internal Error"


_MARKER_PATTERNS: dict[str, re.Pattern[str]] = {
    "java": re.compile(r"Main\.java:(\d+):\s*(.+)"),
    "cpp": re.compile(r"main\.cpp:(\d+)(?::\d+)?:\s*(.+)"),
    "python": re.compile(r'File\s+"main\.py",\s+line\s+(\d+)(?:,\s*(.*))?'),
}


def extract_error_markers(stderr: str, language: str) -> list[ErrorMarker]:
    """Extract editor marker items from already line-mapped compiler/error text."""
    pattern = _MARKER_PATTERNS.get(language)
    if pattern is None or not stderr:
        return []
    lines = stderr.splitlines()
    markers: list[ErrorMarker] = []
    for idx, line in enumerate(lines):
        match = pattern.search(line)
        if not match:
            continue
        line_no = max(1, int(match.group(1)))
        message = (match.group(2) or "").strip()
        if not message and idx + 1 < len(lines):
            message = lines[idx + 1].strip()
        markers.append(ErrorMarker(line=line_no, message=message or "Error"))
    return markers


class CaseResult(BaseModel):
    ordinal: int
    input: Any
    expected: Any
    actual: Any = None
    passed: bool
    stdout: str | None = None
    error: str | None = None


class RunResponse(BaseModel):
    verdict: RunVerdict
    passed: int
    total: int
    time_ms: int | None = None
    memory_kb: int | None = None
    cases: list[CaseResult] = []
    compile_error: str | None = None
    stderr: str | None = None
    stdout: str | None = None
    markers: list[ErrorMarker] = []


def to_time_ms(raw_time: str | None) -> int | None:
    if not raw_time:
        return None
    try:
        return int(round(float(raw_time) * 1000))
    except ValueError:
        return None


def build_error_response(
    verdict: RunVerdict,
    total: int,
    language: str,
    offset: int,
    line_count: int,
    raw_stdout: str | None,
    raw_stderr: str | None,
    raw_compile: str | None,
    time_ms: int | None,
    memory_kb: int | None,
) -> RunResponse:
    """Build a sanitized non-Accepted RunResponse with mapped error lines."""
    if verdict == "Compilation Error":
        text = truncate_output(raw_compile or raw_stderr or "") or ""
        mapped = map_compiler_errors(text, language, offset, line_count)
        return RunResponse(
            verdict=verdict,
            passed=0,
            total=total,
            compile_error=mapped,
            stdout=raw_stdout,
            markers=extract_error_markers(mapped, language),
        )
    if verdict == "Runtime Error":
        mapped_err = (
            map_compiler_errors(raw_stderr, language, offset, line_count) if raw_stderr else None
        )
        return RunResponse(
            verdict=verdict, passed=0, total=total, time_ms=time_ms,
            memory_kb=memory_kb, stderr=mapped_err, stdout=raw_stdout,
        )
    is_internal = verdict == "Internal Error"
    return RunResponse(
        verdict=verdict, passed=0, total=total, time_ms=time_ms, memory_kb=memory_kb,
        stderr="Internal execution error." if is_internal else raw_stderr,
        stdout=None if is_internal else raw_stdout,
    )
