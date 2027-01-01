"""k-th smallest value in a BST. repair() pulls k into [1, n]."""

from shapes.registry import Bst, Int
from shapes.trees import parse

N, V = 10**4, 10**4
COMPARATOR = "exact"
PRIMARY = "root"
PARAMS = {"root": Bst(Int(-V, V), nodes=(1, N)), "k": Int(1, N)}
SKIP = {"no_answer": "1 <= k <= n, so the k-th value always exists"}
NO_TOO_SLOW = "an O(n) in-order walk cannot be told apart from sorting all values"


def is_valid(args):
    root, k = args
    return k <= len(parse(root)[0])


def is_small(args):
    return len(parse(args[0])[0]) <= 10


def repair(args, rng):
    root, k = args
    n = len(parse(root)[0])
    if k > n:
        k = rng.choice([1, n, rng.randint(1, n), rng.randint(1, n)])
    return [root, k]


def special(category, rng):
    if category == "boundary_answer":
        # k = n on a deep tree: the largest value, at the end of a long in-order walk.
        root = PARAMS["root"].generate("max_worst_case", rng)
        return [root, len(parse(root)[0])]
    if category == "anti_greedy":
        # k in the middle of a complete tree: level order and in-order disagree there.
        root = PARAMS["root"].generate("max_values", rng)
        return [root, rng.randint(2, len(parse(root)[0]) - 1)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[8, 3, 10, 1, 6, None, 14], 4],
    [[5], 1],
    [[2, 1, 3], 3],
]
