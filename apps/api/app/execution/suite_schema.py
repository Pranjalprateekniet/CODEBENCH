"""Pydantic v2 schema and loader for question test-suite bundles (P2-08 / P2-09)."""

import json
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

from app.execution.languages import LanguageId

ComparatorType = Literal["exact", "unordered", "float_tolerance"]
VALID_COMPARATORS: frozenset[str] = frozenset({"exact", "unordered", "float_tolerance"})


class TestCaseEntry(BaseModel):
    """Single public or private test case compatible with TestCase DB rows."""

    input: list[Any]
    expected: Any
    category: str | None = Field(default=None, max_length=64)
    small: bool = False


class WrongSolutionEntry(BaseModel):
    """Labeled buggy implementation that the test suite must reject."""

    label: str = Field(min_length=1, max_length=120)
    language: LanguageId = "python"
    source: str = Field(min_length=1)


class BruteForceOracle(BaseModel):
    """Optional small-input brute-force oracle for differential validation."""

    language: LanguageId = "python"
    source: str = Field(min_length=1)
    generated_inputs: list[list[Any]] = Field(default_factory=list)


class TestSuiteBundle(BaseModel):
    """Validated JSON bundle for test cases, reference solutions, and publish-gate checks."""

    slug: str = Field(min_length=1, max_length=120)
    signature: dict[str, Any]
    comparator: ComparatorType = "exact"
    public_cases: list[TestCaseEntry]
    private_cases: list[TestCaseEntry]
    reference_solutions: dict[LanguageId, str]
    brute_force: BruteForceOracle | None = None
    wrong_solutions: list[WrongSolutionEntry] = Field(default_factory=list)

    @field_validator("signature")
    @classmethod
    def _validate_signature(cls, value: dict[str, Any]) -> dict[str, Any]:
        name = value.get("name")
        params = value.get("params")
        returns = value.get("returns")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("signature.name must be a non-empty string")
        if not isinstance(params, list) or not all(isinstance(p, dict) for p in params):
            raise ValueError("signature.params must be a list of parameter dicts")
        if not isinstance(returns, str) or not returns.strip():
            raise ValueError("signature.returns must be a non-empty string")
        return value

    @field_validator("reference_solutions")
    @classmethod
    def _validate_references(cls, value: dict[LanguageId, str]) -> dict[LanguageId, str]:
        if "python" not in value or not value["python"].strip():
            raise ValueError("reference_solutions must include a non-empty 'python' solution")
        for lang, src in value.items():
            if not src.strip():
                raise ValueError(f"reference_solutions['{lang}'] must be non-empty")
        return value


def canonical_input_key(case_input: list[Any]) -> str:
    """Return a canonical JSON string key for duplicate-input detection."""
    return json.dumps(case_input, sort_keys=True, separators=(",", ":"))


def verify_json_roundtrip(bundle: TestSuiteBundle) -> None:
    """Ensure the bundle survives JSON serialization and re-parsing identically."""
    dumped = bundle.model_dump_json()
    reparsed = TestSuiteBundle.model_validate_json(dumped)
    if reparsed.model_dump() != bundle.model_dump():
        raise ValueError("Bundle failed JSON round-trip equality check")


def load_suite_file(path: Path) -> TestSuiteBundle:
    """Load, validate, and round-trip check a test-suite JSON bundle."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    bundle = TestSuiteBundle.model_validate(raw)
    verify_json_roundtrip(bundle)
    return bundle

