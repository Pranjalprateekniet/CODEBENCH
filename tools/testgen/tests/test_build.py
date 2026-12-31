"""Engine and build gates, on small fake problems (real problems: test_problems.py)."""

import types

import pytest

import build
import engine
from app.execution.suite_schema import canonical_input_key
from shapes.registry import LOWERCASE, Array, EdgeList, Int, Str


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


def categories(cases):
    return [category for _, category in cases]


def test_private_inputs_are_14_distinct_and_deterministic():
    problem = fake_problem()
    cases = engine.private_inputs(problem, "demo", problem.PUBLIC)
    assert len(cases) == 14
    keys = {canonical_input_key(args) for args, _ in cases}
    assert len(keys) == 14
    assert not keys & {canonical_input_key(a) for a in problem.PUBLIC}
    assert categories(cases)[-3:] == list(engine.FILLER_SLOTS[:3])
    assert engine.private_inputs(problem, "demo", problem.PUBLIC) == cases


def test_unhandled_problem_slot_fails():
    problem = fake_problem(SKIP={})
    with pytest.raises(engine.EngineError, match="no_answer"):
        engine.private_inputs(problem, "demo", problem.PUBLIC)


def test_problem_rule_violation_fails_instead_of_rerolling():
    problem = fake_problem(is_valid=lambda args: len(args[0]) > 0)
    with pytest.raises(engine.EngineError, match="slot 'min'"):
        engine.private_inputs(problem, "demo", problem.PUBLIC)


def test_slot_covered_by_public_case_is_replaced_by_a_filler():
    # The only "min" input is the empty string, and it is already public.
    problem = fake_problem(PUBLIC=[[""], ["b"], ["c"]])
    cases = engine.private_inputs(problem, "demo", problem.PUBLIC)
    assert len(cases) == 14
    assert "min" not in categories(cases)
    assert categories(cases)[0] == "random_c"


def test_tiny_domain_runs_out_of_distinct_inputs():
    problem = fake_problem(PARAMS={"s": Str("a", length=(0, 2))}, PUBLIC=[])
    with pytest.raises(engine.EngineError, match="no distinct input|ran out of filler"):
        engine.private_inputs(problem, "demo", [])


def test_brute_inputs_are_small_distinct_and_new():
    problem = fake_problem()
    out = engine.brute_inputs(problem, "demo", problem.PUBLIC)
    assert len(out) == engine.BRUTE_COUNT
    assert all(engine.is_small(problem, args) for args in out)
    assert len({canonical_input_key(a) for a in out}) == len(out)
    assert ["a"] not in out


def test_repair_runs_on_engine_and_brute_inputs():
    # Guarantee: the string starts with "x". repair() enforces it; is_valid checks it.
    problem = fake_problem(
        PARAMS={"s": Str(LOWERCASE, length=(1, 50))},
        repair=lambda args, rng: ["x" + args[0][1:]],
        is_valid=lambda args: args[0].startswith("x"),
    )
    cases = engine.private_inputs(problem, "demo", [])
    assert all(args[0].startswith("x") for args, _ in cases)
    assert all(a[0].startswith("x") for a in engine.brute_inputs(problem, "demo", []))


def test_special_fills_unskipped_problem_slots_without_repair():
    calls = []

    def special(category, rng):
        calls.append(category)
        return [category.replace("_", "") + rng.choice("xyz")]  # lowercase only

    problem = fake_problem(
        SKIP={"no_answer": "n/a"}, special=special,
        repair=lambda args, rng: ["r" + args[0][1:]],  # would turn "anti..." into "rnti..."
    )
    cases = engine.private_inputs(problem, "demo", problem.PUBLIC)
    assert categories(cases)[-3:] == ["random_c", "boundary_answer", "anti_greedy"]
    assert cases[-1][0][0].startswith("antigreedy")  # special output is not repaired
    assert calls == ["boundary_answer", "anti_greedy"]


def test_special_output_must_pass_the_gates():
    problem = fake_problem(
        SKIP={}, special=lambda category, rng: ["BAD"], is_valid=lambda args: True
    )
    with pytest.raises(engine.EngineError, match="slot 'no_answer'"):
        engine.private_inputs(problem, "demo", problem.PUBLIC)


def test_is_fair_rejects_generated_inputs_but_not_public_ones():
    problem = fake_problem(is_fair=lambda args: len(args[0]) != 0)
    with pytest.raises(engine.EngineError, match="is_fair"):
        engine.private_inputs(problem, "demo", problem.PUBLIC)
    assert engine.check_args(problem, [""]) is None  # public cases skip is_fair


def test_small_hook_overrides_length_rule():
    problem = fake_problem(is_small=lambda args: args[0] == "a")
    assert engine.is_small(problem, ["a"]) and not engine.is_small(problem, ["b"])


def test_multi_param_shape_spreads_into_args():
    graph = EdgeList(nodes=(1, 20), edges=(0, 40))
    problem = fake_problem(PRIMARY=("n", "edges"), PARAMS={("n", "edges"): graph},
                           PUBLIC=[[1, []], [2, []], [2, [[0, 1]]]])
    assert engine.param_names(problem) == ["n", "edges"]
    cases = engine.private_inputs(problem, "demo", problem.PUBLIC)
    assert all(len(args) == 2 and isinstance(args[0], int) for args, _ in cases)
    signature = {"name": "f", "params": [{"name": "n", "type": "int"},
                                         {"name": "edges", "type": "int[][]"}], "returns": "int"}
    build.check_problem(problem, signature)
    wrong = {**signature, "params": [{"name": "n", "type": "int"},
                                     {"name": "edges", "type": "int[]"}]}
    with pytest.raises(build.BuildError, match="signature says"):
        build.check_problem(problem, wrong)


def test_signature_mismatch_is_rejected():
    signature = {"name": "f", "params": [{"name": "s", "type": "int[]"}], "returns": "int"}
    with pytest.raises(build.BuildError, match="signature says"):
        build.check_problem(fake_problem(), signature)
    ok = fake_problem(PARAMS={"s": Array(Int(0, 9), length=(0, 5))}, PUBLIC=[[[1]], [[2]], [[3]]])
    build.check_problem(ok, signature)


def test_bad_public_case_is_rejected():
    signature = {"name": "f", "params": [{"name": "s", "type": "String"}], "returns": "int"}
    with pytest.raises(build.BuildError, match="public case"):
        build.check_problem(fake_problem(PUBLIC=[["a"], ["b"], ["UPPER"]]), signature)


def test_answer_balance_gate():
    from app.execution.suite_schema import TestCaseEntry

    def cases(answers):
        return [TestCaseEntry(input=[i], expected=a) for i, a in enumerate(answers)]

    build.check_private_cases(cases([True] * 7 + [False] * 7))  # exactly half is fine
    with pytest.raises(build.BuildError, match="answer balance"):
        build.check_private_cases(cases([-1] * 8 + list(range(6))))
    with pytest.raises(build.BuildError, match="14 private cases"):
        build.check_private_cases(cases([1, 2]))
