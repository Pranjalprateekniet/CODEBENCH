"""Deepest common ancestor of two labels in a binary tree with distinct labels.
repair() makes labels distinct and picks p and q (sometimes one above the other)."""

from shapes.registry import BinaryTree, Int
from shapes.trees import parse, path_structure, serialize

LO, HI, N = -10**9, 10**9, 10**4
COMPARATOR = "exact"
PRIMARY = "root"
ROOT = BinaryTree(Int(LO, HI), nodes=(2, N))
PARAMS = {"root": ROOT, "p": Int(LO, HI), "q": Int(LO, HI)}
SKIP = {"no_answer": "p and q are always in the tree, so an ancestor always exists"}


def is_valid(args):
    root, p, q = args
    vals = parse(root)[0]
    return len(set(vals)) == len(vals) and p != q and p in vals and q in vals


def is_small(args):
    # The level-order list carries nulls, so count nodes instead of list entries.
    return len(parse(args[0])[0]) <= 10


def parents(left, right):
    par = [-1] * len(left)
    for node, (a, b) in enumerate(zip(left, right, strict=True)):
        for child in (a, b):
            if child != -1:
                par[child] = node
    return par


def distinct(vals, rng):
    """Replace repeated labels with unused ones (small trees get small labels)."""
    used, out = set(), []
    pool = range(0, 100) if len(vals) <= 10 else range(LO, HI + 1)
    for v in vals:
        while v in used:
            v = rng.choice(pool)
        used.add(v)
        out.append(v)
    return out


def repair(args, rng):
    vals, left, right = parse(args[0])
    vals = distinct(vals, rng)
    a, b = rng.sample(range(len(vals)), 2)
    if rng.random() < 0.3:  # one label above the other: the answer is that label itself
        par, chain = parents(left, right), []
        node = par[b]
        while node != -1:
            chain.append(node)
            node = par[node]
        a = rng.choice(chain) if chain else a
    p, q = (vals[a], vals[b]) if rng.random() < 0.5 else (vals[b], vals[a])
    return [serialize(vals, left, right), p, q]


def labels(n, rng):
    return rng.sample(range(LO, HI + 1), n)


def special(category, rng):
    if category == "boundary_answer":
        # The deepest possible pair: the root and the bottom of a 10**4-deep path.
        left, right = path_structure(N, rng, "zigzag")
        vals = labels(N, rng)
        return [serialize(vals, left, right), vals[0], vals[-1]]
    if category == "anti_greedy":
        # A long path ending in a fork with two long branches: the answer is the fork,
        # deep in the tree, and search-tree reasoning on the labels goes astray.
        stem, arm = rng.randint(100, 2000), rng.randint(100, 2000)
        n = stem + 2 * arm
        left, right = path_structure(n, rng, "zigzag")
        fork, first_b = stem - 1, stem + arm
        left[fork], right[fork] = stem, first_b
        left[first_b - 1] = right[first_b - 1] = -1  # end of the first arm
        vals = labels(n, rng)
        return [serialize(vals, left, right), vals[first_b - 1], vals[n - 1]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[10, 4, 7, 1, 3, None, 9, None, None, 5], 5, 1],
    [[10, 4, 7, 1, 3, None, 9, None, None, 5], 3, 5],
    [[2, 8, 6], 8, 6],
]
