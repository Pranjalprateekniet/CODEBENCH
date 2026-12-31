"""Diameter of a binary tree in edges. No guarantees beyond the shape."""

from shapes.registry import BinaryTree, Int
from shapes.trees import path_structure, serialize

N = 10**4
COMPARATOR = "exact"
PRIMARY = "root"
PARAMS = {"root": BinaryTree(Int(-100, 100), nodes=(1, N))}
SKIP = {
    "no_answer": "every tree has a longest route (0 for a single node)",
}


def is_valid(args):
    return True  # the shape already enforces node count and value range


def is_small(args):
    return len([v for v in args[0] if v is not None]) <= 10


def special(category, rng):
    if category == "boundary_answer":
        # A full 10**4-node zigzag path: the answer is n - 1, and measuring both subtree
        # heights afresh at every node is quadratic.
        left, right = path_structure(N, rng, "zigzag")
        return [serialize([rng.randint(-100, 100) for _ in range(N)], left, right)]
    if category == "anti_greedy":
        # The root has one short arm; below the other arm sits a node with two long
        # branches. The longest route stays under the root, so heights at the root lie.
        top, arm = rng.randint(50, 500), rng.randint(500, 2000)
        n = 1 + top + 2 * arm
        left, right = path_structure(n, rng, "zigzag")
        left[0], right[0] = -1, 1                       # root -> stem 1..top
        fork = top
        left[fork], right[fork] = top + 1, top + arm + 1
        left[top + arm] = right[top + arm] = -1         # end of the first branch
        vals = [rng.randint(-100, 100) for _ in range(n)]
        return [serialize(vals, left, right)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[8, 3, 9, 1, None, None, 4, 7]],
    [[5]],
    [[1, 2, None, 3, 4, 5, None, None, 6]],
]
