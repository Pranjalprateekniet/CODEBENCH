"""check_refs.py compiles references through the judge's harness wrapper."""

import shutil

import pytest

import check_refs

needs_gxx = pytest.mark.skipif(shutil.which("g++") is None, reason="g++ not installed")
SIGNATURE = {"name": "square", "params": [{"name": "x", "type": "int"}], "returns": "int"}


@needs_gxx
def test_cpp_reference_runs_through_the_harness():
    source = "class Solution {\npublic:\n    int square(int x) { return x * x; }\n};\n"
    outputs, error = check_refs.run_reference("cpp", source, SIGNATURE, [[3], [-4]])
    assert error is None and outputs == [9, 16]


@needs_gxx
def test_cpp_signed_overflow_is_caught_by_ubsan():
    source = "class Solution {\npublic:\n    int square(int x) { return x * x; }\n};\n"
    outputs, error = check_refs.run_reference("cpp", source, SIGNATURE, [[100000]])
    assert outputs is None and "runtime error" in error


@needs_gxx
def test_suite_check_reports_ok_or_skip_per_language():
    results = {lang: status for lang, status, _ in check_refs.check_suite("pair-sum-indices")}
    assert results["cpp"] == "OK"
    assert results["java"] == ("SKIP" if shutil.which("javac") is None else "OK")
