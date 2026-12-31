"""Average of node values at each depth. No guarantees beyond the shape."""

from shapes.registry import BinaryTree, Int
from shapes.trees import complete_structure, random_structure, serialize

HI = 10**9
COMPARATOR = "float_tolerance"
PRIMARY = "root"
PARAMS = {
    "root": BinaryTree(Int(-HI, HI), nodes=(1, 10**4)),
}
SKIP = {"no_answer": "every tree has at least one node, so at least one average"}


def is_valid(args):
    return True  # the shape already enforces node count and value range


def special(category, rng):
    if category == "boundary_answer":
        # 10**4 nodes all at 10**9: the last level sums to ~5 * 10**12, past 32-bit ints.
        n = 10**4
        left, right = complete_structure(n)
        return [serialize([HI] * n, left, right)]
    if category == "anti_greedy":
        # Single-digit values, so averages like 2.5 are far outside the float tolerance:
        # integer division (truncating 2.5 to 2.0) cannot hide behind huge magnitudes.
        n = rng.randint(200, 1000)
        left, right = random_structure(n, rng)
        return [serialize([rng.randint(-9, 9) for _ in range(n)], left, right)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[3, 9, 20, None, None, 15, 7]],
    [[5]],
    [[1, 2, 3]],
]
