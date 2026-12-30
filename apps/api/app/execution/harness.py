"""Harness builder, value serialization, output parsing, and line mapping."""

import json
import re
import secrets
from dataclasses import dataclass
from typing import Any

from app.execution.languages import LanguageId, get_language_spec
from app.execution.templates import CPP_TEMPLATE, JAVA_TEMPLATE, PYTHON_DRIVER


class HarnessOutputError(ValueError):
    """Raised when candidate stdout has missing, duplicate, or corrupt delimiters."""


@dataclass(frozen=True)
class TreeNodeData:
    """Canonical level-order representation of a binary tree."""

    values: list[int | None]


@dataclass(frozen=True)
class HarnessBundle:
    language: LanguageId
    source_code: str
    stdin: str
    delimiter: str
    candidate_line_offset: int
    candidate_line_count: int


def generate_delimiter() -> str:
    """Return a randomized per-run delimiter token."""
    return f"__CB_{secrets.token_hex(12)}__"


def serialize_value(value: Any) -> str:
    """Serialize primitives, strings, arrays, or TreeNodeData to canonical JSON."""
    if isinstance(value, TreeNodeData):
        return json.dumps({"__tree__": value.values}, separators=(",", ":"))
    return json.dumps(value, separators=(",", ":"))


def deserialize_value(raw: str) -> Any:
    """Deserialize JSON output back into Python values or TreeNodeData."""
    parsed = json.loads(raw)
    if isinstance(parsed, dict) and set(parsed.keys()) == {"__tree__"}:
        return TreeNodeData(values=parsed["__tree__"])
    return parsed


def _find_candidate_offset(rendered: str, candidate_code: str) -> int:
    first_line = candidate_code.splitlines()[0] if candidate_code.splitlines() else ""
    if not first_line:
        return 0
    for idx, line in enumerate(rendered.splitlines()):
        if line == first_line:
            return idx
    return 0


def build_harness(
    *,
    language: str,
    candidate_code: str,
    signature: dict[str, Any],
    test_inputs: list[list[Any]],
    delimiter: str | None = None,
) -> HarnessBundle:
    """Wrap candidate code in a single-execution driver with a per-run delimiter."""
    spec = get_language_spec(language)
    if delimiter is None:
        delimiter = generate_delimiter()
        while delimiter in candidate_code:
            delimiter = generate_delimiter()
    elif delimiter in candidate_code:
        raise ValueError("Candidate code contains the active run delimiter")

    params = signature.get("params", [])
    tree_indices = {i for i, p in enumerate(params) if p.get("type") == "TreeNode"}
    list_indices = {i for i, p in enumerate(params) if p.get("type") == "ListNode"}
    returns_tree = signature.get("returns") == "TreeNode"
    returns_list = signature.get("returns") == "ListNode"
    method_name = str(signature.get("name", "solve"))

    if spec.id == "python":
        rendered = PYTHON_DRIVER.format(
            candidate_code=candidate_code.rstrip(),
            tree_param_indices=sorted(tree_indices),
            list_param_indices=sorted(list_indices),
            method_name=method_name,
            returns_tree=returns_tree,
            returns_list=returns_list,
            delimiter=delimiter,
        )
    elif spec.id == "java":
        rendered = JAVA_TEMPLATE.format(
            candidate_code=candidate_code.rstrip(),
            delimiter=delimiter,
        )
    else:
        rendered = CPP_TEMPLATE.format(
            candidate_code=candidate_code.rstrip(),
            delimiter=delimiter,
        )

    serialized_cases = [
        [v.values if isinstance(v, TreeNodeData) else v for v in case]
        for case in test_inputs
    ]
    offset = _find_candidate_offset(rendered, candidate_code)
    line_count = max(1, len(candidate_code.splitlines()))
    return HarnessBundle(
        language=spec.id,
        source_code=rendered,
        stdin=json.dumps(serialized_cases, separators=(",", ":")),
        delimiter=delimiter,
        candidate_line_offset=offset,
        candidate_line_count=line_count,
    )


def parse_harness_output(stdout: str, delimiter: str, expected_count: int) -> list[Any]:
    """Extract and validate per-case outputs, rejecting spoofed/duplicate lines."""
    prefix = f"{delimiter}:"
    results: dict[int, Any] = {}
    for line in stdout.splitlines():
        if not line.startswith(prefix):
            continue
        rest = line[len(prefix) :]
        idx_str, sep, payload = rest.partition(":")
        if not sep or not idx_str.isdigit():
            raise HarnessOutputError("Malformed harness delimiter line")
        idx = int(idx_str)
        if idx < 0 or idx >= expected_count:
            raise HarnessOutputError(f"Out-of-range case index {idx}")
        if idx in results:
            raise HarnessOutputError(f"Duplicate output for case index {idx}")
        results[idx] = json.loads(payload)

    if len(results) != expected_count:
        raise HarnessOutputError(
            f"Expected {expected_count} harness outputs, got {len(results)}"
        )
    return [results[i] for i in range(expected_count)]


_LINE_PATTERNS: dict[str, re.Pattern[str]] = {
    "java": re.compile(r"(Main\.java:)(\d+)"),
    "cpp": re.compile(r"(main\.cpp:)(\d+)"),
    "python": re.compile(r'(\bline )(\d+)'),
}


def map_compiler_errors(
    stderr: str,
    language: str,
    line_offset: int,
    candidate_line_count: int | None = None,
) -> str:
    """Map harness compiler/traceback line numbers back to candidate editor lines."""
    pattern = _LINE_PATTERNS.get(language)
    if pattern is None or not stderr:
        return stderr

    def _replace(match: re.Match[str]) -> str:
        raw_line = int(match.group(2))
        mapped = max(1, raw_line - line_offset)
        if candidate_line_count is not None:
            mapped = min(mapped, max(1, candidate_line_count))
        return f"{match.group(1)}{mapped}"

    return pattern.sub(_replace, stderr)
