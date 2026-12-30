"""Differential test-suite validator and publish gate (Task P2-08)."""

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from app.execution.local_runner import ExecutionBackend, run_python_subprocess
from app.execution.suite_schema import (
    VALID_COMPARATORS,
    TestCaseEntry,
    TestSuiteBundle,
    canonical_input_key,
    load_suite_file,
    verify_json_roundtrip,
)
from app.execution.verdicts import compare_outputs


@dataclass
class ValidationReport:
    """Result of running all publish-gate checks on a single TestSuiteBundle."""

    slug: str
    passed: bool
    errors: list[str] = field(default_factory=list)


def _check_hygiene(bundle: TestSuiteBundle) -> list[str]:
    errors: list[str] = []
    if bundle.comparator not in VALID_COMPARATORS:
        errors.append(f"Invalid comparator: {bundle.comparator}")
    if not bundle.public_cases:
        errors.append("public_cases must be non-empty")
    if not bundle.private_cases:
        errors.append("private_cases must be non-empty")
    if not bundle.wrong_solutions:
        errors.append("wrong_solutions must be non-empty for publish gate")

    seen: dict[str, str] = {}
    for split, cases in (("public", bundle.public_cases), ("private", bundle.private_cases)):
        for idx, case in enumerate(cases):
            key = canonical_input_key(case.input)
            location = f"{split}[{idx}]"
            if key in seen:
                errors.append(f"Duplicate input at {location} (already seen at {seen[key]})")
            else:
                seen[key] = location

    try:
        verify_json_roundtrip(bundle)
    except ValueError as exc:
        errors.append(str(exc))
    return errors


def _compare_pair(
    actual_list: list[Any],
    expected_list: list[Any],
    comparator: str,
    label: str,
) -> list[str]:
    errors: list[str] = []
    for idx, (act, exp) in enumerate(zip(actual_list, expected_list, strict=True)):
        if not compare_outputs(act, exp, comparator):
            errors.append(f"{label}[{idx}]: expected {exp!r}, got {act!r}")
    return errors


def _check_references(
    bundle: TestSuiteBundle,
    all_cases: list[TestCaseEntry],
    backend: ExecutionBackend,
    timeout_sec: float,
) -> tuple[list[str], list[Any] | None]:
    errors: list[str] = []
    inputs = [c.input for c in all_cases]
    expected = [c.expected for c in all_cases]
    python_outputs: list[Any] | None = None

    for lang, source in bundle.reference_solutions.items():
        if lang != "python" and backend is run_python_subprocess:
            continue
        outcome = backend(lang, source, bundle.signature, inputs, timeout_sec)
        if outcome.verdict != "Accepted" or outcome.outputs is None:
            errors.append(f"Reference ({lang}) failed with {outcome.verdict}: {outcome.error}")
            continue
        label = f"Reference ({lang}) mismatch at case"
        errors.extend(_compare_pair(outcome.outputs, expected, bundle.comparator, label))
        if lang == "python":
            python_outputs = outcome.outputs
    return errors, python_outputs


def _check_brute_force(
    bundle: TestSuiteBundle,
    all_cases: list[TestCaseEntry],
    ref_outputs: list[Any] | None,
    backend: ExecutionBackend,
    timeout_sec: float,
) -> list[str]:
    oracle = bundle.brute_force
    if oracle is None:
        return []
    errors: list[str] = []
    small_idx = [i for i, c in enumerate(all_cases) if c.small] or list(range(min(5, len(all_cases))))  # noqa: E501
    small_in = [all_cases[i].input for i in small_idx]
    bf_out = backend(oracle.language, oracle.source, bundle.signature, small_in, timeout_sec)
    if bf_out.verdict != "Accepted" or bf_out.outputs is None:
        return [f"Brute-force oracle failed with {bf_out.verdict}: {bf_out.error}"]
    for pos, idx in enumerate(small_idx):
        bf_val, exp_val = bf_out.outputs[pos], all_cases[idx].expected
        if not compare_outputs(bf_val, exp_val, bundle.comparator):
            errors.append(f"Brute-force vs expected at case[{idx}]: {bf_val!r} != {exp_val!r}")
        if ref_outputs is not None and not compare_outputs(ref_outputs[idx], bf_val, bundle.comparator):  # noqa: E501
            errors.append(f"Reference vs brute-force at case[{idx}]: {ref_outputs[idx]!r} != {bf_val!r}")  # noqa: E501
    if oracle.generated_inputs:
        gen_in = oracle.generated_inputs
        gen_bf = backend(oracle.language, oracle.source, bundle.signature, gen_in, timeout_sec)
        ref_src = bundle.reference_solutions["python"]
        gen_ref = backend("python", ref_src, bundle.signature, gen_in, timeout_sec)
        if gen_bf.verdict != "Accepted" or gen_bf.outputs is None:
            errors.append(f"Brute-force failed on generated inputs: {gen_bf.verdict}")
        elif gen_ref.verdict != "Accepted" or gen_ref.outputs is None:
            errors.append(f"Reference failed on generated inputs: {gen_ref.verdict}")
        else:
            msg = "Reference vs brute-force mismatch on generated"
            errors.extend(_compare_pair(gen_ref.outputs, gen_bf.outputs, bundle.comparator, msg))
    return errors


def _check_wrong_solutions(
    bundle: TestSuiteBundle,
    all_cases: list[TestCaseEntry],
    backend: ExecutionBackend,
    timeout_sec: float,
) -> list[str]:
    errors: list[str] = []
    inputs = [c.input for c in all_cases]
    for ws in bundle.wrong_solutions:
        outcome = backend(ws.language, ws.source, bundle.signature, inputs, timeout_sec)
        if outcome.verdict == "Accepted" and outcome.outputs is not None:
            all_match = all(
                compare_outputs(act, case.expected, bundle.comparator)
                for act, case in zip(outcome.outputs, all_cases, strict=True)
            )
            if all_match:
                errors.append(f"Wrong solution '{ws.label}' ({ws.language}) was Accepted")
    return errors


def validate_bundle(
    bundle: TestSuiteBundle,
    *,
    backend: ExecutionBackend = run_python_subprocess,
    timeout_sec: float = 2.5,
) -> ValidationReport:
    """Run all publish-gate checks against a TestSuiteBundle."""
    errors = _check_hygiene(bundle)
    if errors:
        return ValidationReport(slug=bundle.slug, passed=False, errors=errors)

    all_cases = [*bundle.public_cases, *bundle.private_cases]
    ref_errors, ref_outputs = _check_references(bundle, all_cases, backend, timeout_sec)
    errors.extend(ref_errors)
    errors.extend(_check_brute_force(bundle, all_cases, ref_outputs, backend, timeout_sec))
    errors.extend(_check_wrong_solutions(bundle, all_cases, backend, timeout_sec))
    return ValidationReport(slug=bundle.slug, passed=len(errors) == 0, errors=errors)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate CodeBench question test-suite bundles.")
    parser.add_argument("target", type=Path, help="Path to a suite JSON file or directory")
    parser.add_argument("--timeout", type=float, default=2.5, help="Per-run timeout in seconds")
    args = parser.parse_args(argv)

    paths = sorted(args.target.glob("*.json")) if args.target.is_dir() else [args.target]
    if not paths:
        print(f"FAIL: no JSON suite files found in {args.target}", file=sys.stderr)
        return 1

    all_passed = True
    for path in paths:
        try:
            bundle = load_suite_file(path)
            report = validate_bundle(bundle, timeout_sec=args.timeout)
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL {path.name}: {exc}")
            all_passed = False
            continue

        if report.passed:
            print(f"PASS {report.slug}")
        else:
            all_passed = False
            print(f"FAIL {report.slug}: {'; '.join(report.errors)}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
