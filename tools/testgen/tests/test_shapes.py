"""Every shape keeps the shape contract for every engine slot."""

import random

import pytest

from engine import ENGINE_SLOTS
from shapes.registry import (
    LOWERCASE,
    PRINTABLE_ASCII,
    Array,
    Bool,
    Double,
    Int,
    Matrix,
    Permutation,
    SortedDistinct,
    Str,
    check_shape,
)

SHAPES = {
    "int": Int(-10**9, 10**9),
    "int_positive": Int(1, 50),
    "bool": Bool(),
    "str_printable": Str(PRINTABLE_ASCII, length=(0, 2000)),
    "str_lower": Str(LOWERCASE, length=(1, 300)),
    "array_int": Array(Int(-10**9, 10**9), length=(1, 2000)),
    "array_nonneg": Array(Int(0, 100), length=(2, 500)),
    "array_double": Array(Double(-1000, 1000), length=(0, 300)),
    "permutation": Permutation(length=(1, 2000)),
    "permutation_1": Permutation(length=(0, 50), base=1),
    "sorted_distinct": SortedDistinct(Int(-10**4, 10**4), length=(1, 2000)),
    "sorted_distinct_pos": SortedDistinct(Int(100, 5000), length=(2, 300)),
    "matrix": Matrix(Int(-100, 100), rows=(1, 60), cols=(1, 60)),
}


@pytest.mark.parametrize("name", SHAPES)
@pytest.mark.parametrize("slot", ENGINE_SLOTS)
def test_every_slot_is_valid(name, slot):
    shape = SHAPES[name]
    for seed in range(3):
        value = shape.generate(slot, random.Random(f"{name}:{slot}:{seed}"))
        assert shape.is_valid(value), (name, slot, value)
    label = shape.category_name(slot)
    assert isinstance(label, str) and 0 < len(label) <= 64  # TestCaseEntry.category limit


@pytest.mark.parametrize("name", SHAPES)
def test_generate_small_is_valid_and_small(name):
    shape = SHAPES[name]
    for seed in range(30):
        value = shape.generate_small(random.Random(seed))
        assert shape.is_valid(value), (name, value)
        if isinstance(value, (list, str)):
            assert len(value) <= 12


@pytest.mark.parametrize("name", SHAPES)
def test_generation_is_deterministic(name):
    shape = SHAPES[name]
    first = shape.generate("random_b", random.Random("seed"))
    assert shape.generate("random_b", random.Random("seed")) == first


def test_slots_follow_their_meaning():
    rng = random.Random(0)
    arr = SHAPES["array_int"]
    assert len(arr.generate("min", rng)) == 1
    assert len(arr.generate("max_random", rng)) == 2000
    asc = arr.generate("sorted_asc", rng)
    assert asc == sorted(asc)
    assert len(set(arr.generate("all_equal", rng))) == 1
    assert len(set(arr.generate("max_worst_case", rng))) == 2000  # all distinct
    assert SHAPES["str_printable"].generate("min", rng) == ""
    assert SHAPES["permutation"].generate("sorted_desc", rng) == list(range(999, -1, -1))


def test_shapes_rename_meaningless_slots():
    assert SHAPES["permutation"].category_name("all_equal") == "one_swap"
    assert SHAPES["str_printable"].category_name("zeros_negatives") == "edge_chars"
    assert SHAPES["array_int"].category_name("sorted_asc") == "sorted_asc"


def test_invalid_values_are_rejected():
    assert not Int(0, 5).is_valid(True)  # JSON true is not an int
    assert not Int(0, 5).is_valid(6)
    assert not Str(LOWERCASE, length=(0, 5)).is_valid("abC")
    assert not Permutation(length=(0, 5)).is_valid([0, 0, 1])
    assert not SortedDistinct(Int(0, 9), length=(0, 5)).is_valid([1, 1])
    assert not Matrix(Int(0, 9), rows=(1, 3), cols=(1, 3)).is_valid([[1, 2], [3]])


def test_registry_checks_wire_types():
    check_shape("nums", SHAPES["array_int"], "int[]")
    check_shape("grid", SHAPES["matrix"], "int[][]")
    with pytest.raises(ValueError, match="signature says"):
        check_shape("nums", SHAPES["array_int"], "String")
    with pytest.raises(ValueError, match="not supported"):
        check_shape("x", Double(0, 1), "double")  # no scalar double on the wire
    with pytest.raises(ValueError, match="not supported"):
        check_shape("flags", Array(Bool(), length=(0, 3)), "boolean[]")
