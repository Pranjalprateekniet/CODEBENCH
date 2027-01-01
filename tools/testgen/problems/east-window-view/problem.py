"""Rightmost node value on each level of a binary tree. No guarantees."""

from shapes.registry import BinaryTree, Int
from shapes.trees import parse, path_structure, serialize

N = 10**4
COMPARATOR = "exact"
PRIMARY = "root"
PARAMS = {"root": BinaryTree(Int(-100, 100), nodes=(0, N))}
SKIP = {
    "no_answer": "every tree has a view (empty for an empty tree)",
    "boundary_answer": "covered by the skewed slots: a path shows every node",
}
NO_TOO_SLOW = "one level-order pass is O(n); there is no natural slower method"


def is_valid(args):
    return True  # the shape already enforces node count and value range


def is_small(args):
    return len(parse(args[0])[0]) <= 10


def special(category, rng):
    if category == "anti_greedy":
        # The root's right arm is short and the left arm is long: below the right arm's
        # end, the visible nodes come from the left side.
        short, long_ = rng.randint(2, 20), rng.randint(100, 3000)
        n = 1 + short + long_
        left, right = [-1] * n, [-1] * n
        right[0] = 1
        for i in range(1, short):
            right[i] = i + 1
        left[0] = short + 1
        arm_l, arm_r = path_structure(long_, rng, "zigzag")
        for i in range(long_):
            for src, dst in ((arm_l, left), (arm_r, right)):
                if src[i] != -1:
                    dst[short + 1 + i] = short + 1 + src[i]
        return [serialize([rng.randint(-100, 100) for _ in range(n)], left, right)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 2, 3, 4]],
    [[5, None, 8, None, 2]],
    [[]],
]
