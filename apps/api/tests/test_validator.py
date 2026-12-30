"""End-to-end offline tests for the differential test-suite validator (P2-08)."""

import json
from pathlib import Path
from typing import Any

from app.execution.suite_schema import (
    BruteForceOracle,
    TestCaseEntry,
    TestSuiteBundle,
    WrongSolutionEntry,
)
from app.execution.validator import main as validator_main
from app.execution.validator import validate_bundle

_SIGNATURE: dict[str, Any] = {
    "name": "maxSubarraySum",
    "params": [{"name": "nums", "type": "int[]"}],
    "returns": "int",
}

_REF_PYTHON = """
class Solution:
    def maxSubarraySum(self, nums):
        best = cur = nums[0]
        for x in nums[1:]:
            cur = max(x, cur + x)
            best = max(best, cur)
        return best
""".strip()

_BRUTE_FORCE_PYTHON = """
class Solution:
    def maxSubarraySum(self, nums):
        best = nums[0]
        for i in range(len(nums)):
            total = 0
            for j in range(i, len(nums)):
                total += nums[j]
                if total > best:
                    best = total
        return best
""".strip()

_WRONG_SOLUTIONS = [
    WrongSolutionEntry(
        label="off-by-one-skips-last",
        source=(
            "class Solution:\n"
            "    def maxSubarraySum(self, nums):\n"
            "        best = cur = nums[0]\n"
            "        for x in nums[1:-1]:\n"
            "            cur = max(x, cur + x)\n"
            "            best = max(best, cur)\n"
            "        return best"
        ),
    ),
    WrongSolutionEntry(
        label="edge-case-all-negative-returns-zero",
        source=(
            "class Solution:\n"
            "    def maxSubarraySum(self, nums):\n"
            "        best = cur = 0\n"
            "        for x in nums:\n"
            "            cur = max(0, cur + x)\n"
            "            best = max(best, cur)\n"
            "        return best"
        ),
    ),
    WrongSolutionEntry(
        label="public-only-hardcode",
        source=(
            "class Solution:\n"
            "    def maxSubarraySum(self, nums):\n"
            "        if nums == [-2, 1, -3, 4, -1, 2, 1, -5, 4]:\n"
            "            return 6\n"
            "        return nums[0]"
        ),
    ),
    WrongSolutionEntry(
        label="infinite-loop-tle",
        source=(
            "class Solution:\n"
            "    def maxSubarraySum(self, nums):\n"
            "        while True:\n"
            "            pass"
        ),
    ),
]


def _make_valid_bundle() -> TestSuiteBundle:
    return TestSuiteBundle(
        slug="max-subarray-sum",
        signature=_SIGNATURE,
        comparator="exact",
        public_cases=[
            TestCaseEntry(input=[[-2, 1, -3, 4, -1, 2, 1, -5, 4]], expected=6, small=True),
            TestCaseEntry(input=[[1, 2, 3]], expected=6, small=True),
        ],
        private_cases=[
            TestCaseEntry(input=[[-5, -2, -8]], expected=-2, category="all_negative", small=True),
            TestCaseEntry(input=[[4, -1, 2, 1]], expected=6, category="edge", small=True),
            TestCaseEntry(input=[[10, -3, 5]], expected=12, category="trailing_gain"),
        ],
        reference_solutions={"python": _REF_PYTHON},
        brute_force=BruteForceOracle(
            language="python",
            source=_BRUTE_FORCE_PYTHON,
            generated_inputs=[[[1, -2, 3, 4]], [[-3, -1, -2]]],
        ),
        wrong_solutions=list(_WRONG_SOLUTIONS),
    )


def test_valid_bundle_passes_publish_gate() -> None:
    report = validate_bundle(_make_valid_bundle(), timeout_sec=1.0)
    assert report.passed is True
    assert report.errors == []


def test_reference_vs_brute_force_disagreement_fails() -> None:
    bundle = _make_valid_bundle()
    assert bundle.brute_force is not None
    bundle.brute_force.source = (
        "class Solution:\n"
        "    def maxSubarraySum(self, nums):\n"
        "        return sum(nums)"
    )
    report = validate_bundle(bundle, timeout_sec=1.0)
    assert report.passed is False
    assert any("Brute-force" in err or "brute-force" in err for err in report.errors)


def test_corrupted_expected_output_fails() -> None:
    bundle = _make_valid_bundle()
    bundle.private_cases[0].expected = 999
    report = validate_bundle(bundle, timeout_sec=1.0)
    assert report.passed is False
    assert any("mismatch" in err for err in report.errors)


def test_weak_suite_allowing_wrong_solution_fails() -> None:
    bundle = _make_valid_bundle()
    # Keep only positive cases where edge-case-all-negative-returns-zero passes
    bundle.public_cases = [TestCaseEntry(input=[[1, 2, 3]], expected=6, small=True)]
    bundle.private_cases = [TestCaseEntry(input=[[2, -1, 4]], expected=5, small=True)]
    bundle.wrong_solutions = [
        ws for ws in _WRONG_SOLUTIONS if ws.label == "edge-case-all-negative-returns-zero"
    ]
    report = validate_bundle(bundle, timeout_sec=1.0)
    assert report.passed is False
    assert any("was Accepted" in err for err in report.errors)


def test_duplicate_input_across_public_and_private_fails() -> None:
    bundle = _make_valid_bundle()
    bundle.private_cases.append(TestCaseEntry(input=[[1, 2, 3]], expected=6))
    report = validate_bundle(bundle, timeout_sec=1.0)
    assert report.passed is False
    assert any("Duplicate input" in err for err in report.errors)


def test_cli_entrypoint_passes_and_fails(tmp_path: Path) -> None:
    valid_path = tmp_path / "valid.json"
    valid_path.write_text(
        json.dumps(_make_valid_bundle().model_dump(), indent=2),
        encoding="utf-8",
    )
    assert validator_main([str(valid_path), "--timeout", "1.0"]) == 0

    bad_bundle = _make_valid_bundle()
    bad_bundle.private_cases[0].expected = 12345
    bad_path = tmp_path / "bad.json"
    bad_path.write_text(json.dumps(bad_bundle.model_dump(), indent=2), encoding="utf-8")
    assert validator_main([str(tmp_path), "--timeout", "1.0"]) == 1
