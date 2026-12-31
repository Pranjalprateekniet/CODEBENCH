"""Unit tests for harness generation, value serialization, and line mapping."""

import subprocess
import sys

import pytest

from app.execution.harness import (
    HarnessOutputError,
    TreeNodeData,
    build_harness,
    deserialize_value,
    generate_delimiter,
    map_compiler_errors,
    parse_harness_output,
    serialize_value,
)


@pytest.mark.parametrize(
    "value",
    [
        42,
        True,
        3.5,
        "hello \"world\"",
        [1, 2, 3],
        [[1, 0], [2, 0]],
        TreeNodeData(values=[3, 9, 20, None, None, 15, 7]),
    ],
)
def test_value_round_trip(value: object) -> None:
    encoded = serialize_value(value)
    assert deserialize_value(encoded) == value


def test_per_run_delimiter_uniqueness_and_spoof_guard() -> None:
    delims = {generate_delimiter() for _ in range(25)}
    assert len(delims) == 25

    with pytest.raises(ValueError, match="delimiter"):
        build_harness(
            language="python",
            candidate_code='print("__CB_FIXED__:0:99")',
            signature={"name": "solve", "params": []},
            test_inputs=[[]],
            delimiter="__CB_FIXED__",
        )

    with pytest.raises(HarnessOutputError, match="Duplicate"):
        parse_harness_output("__CB_1__:0:1\n__CB_1__:0:2\n", "__CB_1__", 1)


def test_python_harness_executes_tree_and_array_cases() -> None:
    candidate = (
        "class Solution:\n"
        "    def mirror_sum(self, root, extra):\n"
        "        return [root.val if root else 0, sum(extra)]\n"
    )
    bundle = build_harness(
        language="python",
        candidate_code=candidate,
        signature={
            "name": "mirror_sum",
            "params": [{"name": "root", "type": "TreeNode"}, {"name": "extra", "type": "int[]"}],
            "returns": "int[]",
        },
        test_inputs=[
            [TreeNodeData(values=[3, 9, 20, None, None, 15, 7]), [1, 2, 3]],
            [TreeNodeData(values=[]), [4, 5]],
        ],
    )
    proc = subprocess.run(
        [sys.executable, "-c", bundle.source_code],
        input=bundle.stdin,
        text=True,
        capture_output=True,
        check=True,
    )
    outputs = parse_harness_output(proc.stdout, bundle.delimiter, expected_count=2)
    assert outputs == [[3, 6], [0, 9]]


def test_java_cpp_build_and_unsupported_language() -> None:
    java_src = "import java.util.*;\nclass Solution {\n    int f(int[] a) { return a.length; }\n}"
    java_bundle = build_harness(
        language="java",
        candidate_code=java_src,
        signature={"name": "f", "params": [{"name": "a", "type": "int[]"}], "returns": "int"},
        test_inputs=[[[1, 2]]],
    )
    assert "public class Main" in java_bundle.source_code
    assert java_bundle.source_code.startswith("import java.util.*;")
    assert "asIntArr(row.get(0))" in java_bundle.source_code
    assert java_bundle.candidate_line_offset > 0

    cpp_src = "#include <vector>\nclass Solution {\npublic:\n    int f(std::vector<int>& a) { return a.size(); }\n};"  # noqa: E501
    cpp_bundle = build_harness(
        language="cpp",
        candidate_code=cpp_src,
        signature={"name": "f", "params": [{"name": "a", "type": "int[]"}], "returns": "int"},
        test_inputs=[[[1, 2]]],
    )
    assert "int main()" in cpp_bundle.source_code
    assert "#include <iomanip>" in cpp_bundle.source_code
    assert "setprecision(17)" in cpp_bundle.source_code
    assert "auto a0 = asIntVec(row[0]);" in cpp_bundle.source_code
    assert cpp_bundle.candidate_line_offset > 0

    py_bundle = build_harness(
        language="python",
        candidate_code="class Solution:\n    def f(self) -> list[int]: return []",
        signature={"name": "f", "params": [], "returns": "int[]"},
        test_inputs=[[]],
    )
    assert py_bundle.source_code.startswith("from __future__ import annotations\n")

    with pytest.raises(ValueError, match="Unsupported"):
        build_harness(
            language="rust",
            candidate_code="fn main() {}",
            signature={},
            test_inputs=[],
        )


def test_map_compiler_errors_clamps_safely() -> None:
    assert (
        map_compiler_errors("Main.java:12: error: ';' expected", "java", line_offset=8)
        == "Main.java:4: error: ';' expected"
    )
    assert (
        map_compiler_errors(
            "main.cpp:2:5: error: bad", "cpp", line_offset=10, candidate_line_count=5
        )
        == "main.cpp:1:5: error: bad"
    )
    assert (
        map_compiler_errors(
            'File "main.py", line 99', "python", line_offset=5, candidate_line_count=10
        )
        == 'File "main.py", line 10'
    )
