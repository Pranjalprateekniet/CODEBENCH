"""Tree, linked-list, graph and rotated shapes, plus agreement with the real harness."""

import random

import pytest

from app.execution.local_runner import run_python_subprocess
from engine import ENGINE_SLOTS
from shapes import trees
from shapes.registry import (
    BinaryTree,
    Bst,
    EdgeList,
    Grid,
    Int,
    Intervals,
    LinkedList,
    Ragged,
    Rotated,
    SortedDistinct,
    check_shape,
)

SHAPES = {
    "tree": BinaryTree(Int(-10**9, 10**9), nodes=(1, 3000)),
    "tree_empty_ok": BinaryTree(Int(0, 9), nodes=(0, 500)),
    "bst": Bst(Int(-10**4, 10**4), nodes=(1, 2000)),
    "list": LinkedList(Int(0, 10**4), length=(1, 3000)),
    "graph": EdgeList(nodes=(1, 2000), edges=(0, 4000)),
    "graph_chain": EdgeList(nodes=(1, 2000), edges=(0, 4000), chain=True, order="to_from"),
    "rotated": Rotated(SortedDistinct(Int(-10**9, 10**9), length=(1, 3000))),
    "grid": Grid(rows=(1, 40), cols=(1, 40)),
    "intervals": Intervals(Int(0, 10**6), count=(1, 3000)),
    "ragged": Ragged(Int(-50, 50), rows=(1, 500), total=(0, 3000)),
}


@pytest.mark.parametrize("name", SHAPES)
@pytest.mark.parametrize("slot", ENGINE_SLOTS)
def test_every_slot_is_valid(name, slot):
    shape = SHAPES[name]
    for seed in range(2):
        value = shape.generate(slot, random.Random(f"{name}:{slot}:{seed}"))
        assert shape.is_valid(value), (name, slot, str(value)[:200])
    assert 0 < len(shape.category_name(slot)) <= 64


@pytest.mark.parametrize("name", SHAPES)
def test_generate_small_is_valid(name):
    shape = SHAPES[name]
    for seed in range(30):
        assert shape.is_valid(shape.generate_small(random.Random(seed)))


def test_tree_slots_have_their_structure():
    rng = random.Random(1)
    tree = SHAPES["tree"]
    left = tree.generate("sorted_asc", rng)
    assert tree.category_name("sorted_asc") == "left_skewed"
    assert all(v is None for v in left[2::2])  # every right child is missing
    right = tree.generate("sorted_desc", rng)
    assert all(v is None for v in right[1::2])  # every left child is missing
    assert None not in tree.generate("max_values", rng)  # complete tree
    assert len(trees.parse(tree.generate("max_worst_case", rng))[0]) == 3000


def test_parse_rejects_malformed_level_order():
    assert trees.parse([None, 1]) is None
    assert trees.parse([1, 2, None]) is None  # trailing null is not canonical
    assert trees.parse([1, None, None, 5]) is None  # 5 has no parent
    assert trees.parse([]) == ([], [], [])


def test_bst_is_ordered_and_rejects_disorder():
    bst = SHAPES["bst"]
    assert not bst.is_valid([2, 3, 1])
    assert bst.is_valid([2, 1, 3])
    deep = bst.generate("max_worst_case", random.Random(0))  # 2000-deep path
    assert bst.is_valid(deep)  # in_order is iterative: no recursion limit


@pytest.mark.parametrize("wire", ["TreeNode", "ListNode"])
def test_values_round_trip_through_the_real_harness(wire):
    """The harness builds TreeNode/ListNode from our lists and serializes them back;
    an identity solution must return exactly what we generated."""
    shape = SHAPES["tree"] if wire == "TreeNode" else SHAPES["list"]
    inputs = [[shape.generate(slot, random.Random(slot))] for slot in ENGINE_SLOTS]
    signature = {"name": "same", "params": [{"name": "x", "type": wire}], "returns": wire}
    source = "class Solution:\n    def same(self, x):\n        return x\n"
    outcome = run_python_subprocess("python", source, signature, inputs, 30)
    assert outcome.verdict == "Accepted", outcome.error
    assert outcome.outputs == [case[0] for case in inputs]


def test_edge_list_chain_is_acyclic_with_unique_order():
    shape = SHAPES["graph_chain"]
    for slot in ENGINE_SLOTS:
        n, edges = shape.generate(slot, random.Random(slot))
        pairs = {(after, before) for after, before in edges}
        # Every node except one has a predecessor in the chain: the order is forced.
        firsts = [v for v in range(n) if not any(a == v for a, _ in pairs)]
        assert len(firsts) == 1, slot


def test_edge_list_rejects_bad_graphs():
    shape = SHAPES["graph"]
    assert shape.is_valid([3, [[0, 1], [1, 2]]])
    assert not shape.is_valid([3, [[0, 1], [0, 1]]])  # repeated pair
    assert not shape.is_valid([3, [[1, 1]]])  # self loop
    assert not shape.is_valid([3, [[0, 3]]])  # label out of range
    check_shape(("n", "edges"), shape, ("int", "int[][]"))
    with pytest.raises(ValueError):
        check_shape("edges", shape, "int[][]")


def test_rotated_pivots_and_validity():
    shape = SHAPES["rotated"]
    rng = random.Random(0)
    unrotated = shape.generate("sorted_asc", rng)
    assert unrotated == sorted(unrotated)
    at_end = shape.generate("sorted_desc", rng)
    assert at_end[-1] == min(at_end)
    assert shape.is_valid([3, 4, 1, 2]) and shape.is_valid([1, 2, 3])
    assert not shape.is_valid([3, 1, 4, 2])  # two drops
    assert not shape.is_valid([2, 2, 3])  # not distinct


def test_max_n_caps_max_slots_but_not_worst_case():
    shape = LinkedList(Int(0, 9), length=(1, 5000), max_n=100)
    rng = random.Random(0)
    assert len(shape.generate("max_random", rng)) == 100
    assert len(shape.generate("max_values", rng)) == 100
    assert len(shape.generate("max_worst_case", rng)) == 5000
    assert shape.is_valid([0] * 5000)  # validity still follows the real constraint


def test_intervals_slots_and_validity():
    shape = SHAPES["intervals"]
    rng = random.Random(0)
    disjoint = sorted(shape.generate("max_worst_case", rng))
    assert len(disjoint) == 3000
    assert all(a[1] < b[0] for a, b in zip(disjoint, disjoint[1:]))  # no overlap, no touch
    assert len({tuple(p) for p in shape.generate("all_equal", rng)}) == 1
    starts = [p[0] for p in shape.generate("sorted_asc", rng)]
    assert starts == sorted(starts)
    assert not shape.is_valid([[3, 2]])  # start after end
    assert not shape.is_valid([[1, 2, 3]])


def test_ragged_slots_and_validity():
    shape = SHAPES["ragged"]
    rng = random.Random(0)
    assert len({len(r) for r in shape.generate("all_equal", rng)}) == 1
    grow = [len(r) for r in shape.generate("sorted_asc", rng)]
    assert grow == sorted(grow)
    long_row = shape.generate("max_worst_case", rng)
    assert len(long_row[0]) == 3000 and all(not r for r in long_row[1:])
    assert shape.is_valid([[1, 2], [], [3]])  # rows may differ in length
    assert not shape.is_valid([[1, 99]])  # value out of range
