"""Maximum depth (in nodes) of a binary tree, 0 for an empty tree. No guarantees."""

from shapes.registry import BinaryTree, Int
from shapes.trees import path_structure, serialize

N = 10**4
COMPARATOR = "exact"
PRIMARY = "root"
PARAMS = {"root": BinaryTree(Int(-100, 100), nodes=(0, N))}
SKIP = {
    "no_answer": "every tree has a depth; the empty tree (depth 0) is the min slot",
    "boundary_answer": "covered by max_deep_zigzag: a 10**4-node path has depth 10**4",
}
NO_TOO_SLOW = "every natural solution is one O(n) traversal; there is no slower correct method"


def is_valid(args):
    return True  # the shape already enforces node count and value range


def is_small(args):
    return len([v for v in args[0] if v is not None]) <= 10


def special(category, rng):
    if category == "anti_greedy":
        # A short all-left spine from the root and a long zigzag arm on the right:
        # following left children, or stopping at the first dead end, both fall short.
        spine, arm = rng.randint(2, 20), rng.randint(200, 3000)
        n = 1 + spine + arm
        left, right = [-1] * n, [-1] * n
        for i in range(spine):                          # nodes 0 -> 1 -> ... -> spine
            left[i] = i + 1
        right[0] = spine + 1
        arm_left, arm_right = path_structure(arm, rng, "zigzag")
        for i in range(arm):                            # arm nodes spine+1 .. n-1
            for src, dst in ((arm_left, left), (arm_right, right)):
                if src[i] != -1:
                    dst[spine + 1 + i] = spine + 1 + src[i]
        return [serialize([rng.randint(-100, 100) for _ in range(n)], left, right)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[4, 2, 6, None, 3]],
    [[9]],
    [[1, None, 2, None, 3]],
]
