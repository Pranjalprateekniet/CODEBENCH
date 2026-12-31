"""Every problem folder builds through all gates into exactly the committed suite,
plus unit tests for the problem-specific helpers the specials rely on."""

import random

import pytest

import build
import coverage
from app.execution.suite_schema import TestSuiteBundle

SLUGS = sorted(p.name for p in build.PROBLEMS.iterdir() if p.is_dir())


def test_every_question_has_a_problem_folder():
    questions = sorted(p.stem for p in build.QUESTIONS.glob("*.json"))
    assert SLUGS == questions


@pytest.mark.parametrize("slug", SLUGS)
def test_build_passes_gates_and_matches_committed_file(slug):
    text = build.build(slug)  # raises BuildError if any gate (incl. the validator) fails
    bundle = TestSuiteBundle.model_validate_json(text)
    assert len(bundle.public_cases) == 3 and len(bundle.private_cases) == 14
    assert len(bundle.wrong_solutions) >= 2
    assert len(bundle.brute_force.generated_inputs) == 50
    assert any(case.small for case in bundle.private_cases)  # brute force checks something
    assert len(text.encode()) <= build.SIZE_WARN
    # Determinism: the committed file is exactly what a rebuild produces.
    assert (build.SUITES / f"{slug}.json").read_text() == text


@pytest.mark.parametrize("slug", SLUGS)
def test_every_problem_has_a_too_slow_solution_or_says_why(slug):
    has_file = (build.PROBLEMS / slug / "wrong_too_slow.py").is_file()
    has_reason = hasattr(build.load_problem(slug), "NO_TOO_SLOW")
    assert has_file != has_reason  # exactly one: the solution, or the reason it can't exist


def test_pair_sum_plant_pair_leaves_exactly_one_pair():
    problem = build.load_problem("pair-sum-indices")
    rng = random.Random(0)
    nums = problem.plant_pair([5] * 50, 3, 40, 10, rng)  # all-equal: worst for collisions
    assert problem.count_pairs(nums, 10) == 1
    assert nums[3] + nums[40] == 10


def test_rotated_anti_greedy_defeats_plain_binary_search():
    problem = build.load_problem("rotated-log-search")
    ids, target = problem.special("anti_greedy", random.Random(0))
    assert problem.plain_binary_search(ids, target) != ids.index(target)


def test_course_answer_is_the_lexicographically_smallest_order():
    problem = build.load_problem("course-prereq-schedule")
    assert problem.topo_order(4, [[1, 0], [2, 0], [3, 1], [3, 2]]) == [0, 1, 2, 3]
    assert problem.topo_order(2, [[0, 1], [1, 0]]) is None
    n, edges = problem.special("anti_greedy", random.Random(0))
    assert problem.topo_order(n, edges, smallest_first=False) != problem.topo_order(n, edges)
    n, edges = problem.special("no_answer", random.Random(1))
    assert problem.topo_order(n, edges) is None


def test_bracket_helpers_build_valid_strings():
    problem = build.load_problem("bracket-stream-validator")
    assert problem.is_balanced(problem.mirrored("(]{)"))
    assert problem.is_balanced(problem.random_valid(200, random.Random(1)))
    (swapped,) = problem.special("anti_greedy", random.Random(2))
    assert not problem.is_balanced(swapped)
    assert all(swapped.count(o) == swapped.count(c) for c, o in problem.PAIRS.items())


def test_coverage_reports_skips_and_replacements():
    missing, skipped, replaced = coverage.report("longest-unique-telemetry-window")
    assert missing == [] and len(skipped) == 3 and replaced == []
    assert any(item.startswith("too-slow:") for item in coverage.report("rotated-log-search")[1])
    assert coverage.report("course-prereq-schedule")[2] == ["min"]  # min is a public case
    assert coverage.report("no-such-problem")[0] == ["no problem folder"]
    assert coverage.main(["--strict"]) == 0
