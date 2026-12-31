"""Engine and build gates, proven on longest-unique-telemetry-window."""

import types

import build
import engine
import pytest
from app.execution.suite_schema import TestSuiteBundle, canonical_input_key
from shapes.registry import LOWERCASE, Array, Int, Str

SLUG = "longest-unique-telemetry-window"


def fake_problem(**overrides):
    attrs = {
        "PRIMARY": "s",
        "PARAMS": {"s": Str(LOWERCASE, length=(0, 50))},
        "SKIP": {slot: "n/a" for slot in engine.PROBLEM_SLOTS},
        "PUBLIC": [["a"], ["b"], ["c"]],
        "is_valid": lambda args: True,
    }
    attrs.update(overrides)
    return types.SimpleNamespace(**attrs)


def test_private_inputs_are_14_distinct_and_deterministic():
    problem = fake_problem()
    cases = engine.private_inputs(problem, "demo", problem.PUBLIC)
    assert len(cases) == 14
    keys = {canonical_input_key(args) for args, _ in cases}
    assert len(keys) == 14
    assert not keys & {canonical_input_key(a) for a in problem.PUBLIC}
    assert [c for _, c in cases][-3:] == list(engine.FILLER_SLOTS)
    assert engine.private_inputs(problem, "demo", problem.PUBLIC) == cases


def test_unhandled_problem_slot_fails():
    problem = fake_problem(SKIP={})
    with pytest.raises(engine.EngineError, match="no_answer"):
        engine.private_inputs(problem, "demo", problem.PUBLIC)


def test_problem_rule_violation_fails_instead_of_rerolling():
    problem = fake_problem(is_valid=lambda args: len(args[0]) > 0)
    with pytest.raises(engine.EngineError, match="slot 'min'"):
        engine.private_inputs(problem, "demo", problem.PUBLIC)


def test_tiny_domain_runs_out_of_distinct_inputs():
    problem = fake_problem(PARAMS={"s": Str("a", length=(0, 2))}, PUBLIC=[])
    with pytest.raises(engine.EngineError, match="no distinct input"):
        engine.private_inputs(problem, "demo", [])


def test_brute_inputs_are_small_distinct_and_new():
    problem = fake_problem()
    out = engine.brute_inputs(problem, "demo", problem.PUBLIC)
    assert len(out) == engine.BRUTE_COUNT
    assert all(engine.is_small(problem, args) for args in out)
    assert len({canonical_input_key(a) for a in out}) == len(out)
    assert ["a"] not in out


def test_signature_mismatch_is_rejected():
    signature = {"name": "f", "params": [{"name": "s", "type": "int[]"}], "returns": "int"}
    with pytest.raises(build.BuildError, match="signature says"):
        build.check_problem(fake_problem(), signature)
    ok = fake_problem(PARAMS={"s": Array(Int(0, 9), length=(0, 5))}, PUBLIC=[[[1]], [[2]], [[3]]])
    build.check_problem(ok, signature)


def test_telemetry_build_passes_gates_and_matches_committed_file():
    text = build.build(SLUG)  # raises BuildError if the validator rejects the suite
    bundle = TestSuiteBundle.model_validate_json(text)
    assert len(bundle.public_cases) == 3 and len(bundle.private_cases) == 14
    assert len(bundle.wrong_solutions) >= 2
    assert max(len(c.input[0]) for c in bundle.private_cases) == 10**5
    # Determinism: the committed file is exactly what a rebuild produces.
    assert (build.SUITES / f"{SLUG}.json").read_text() == text
