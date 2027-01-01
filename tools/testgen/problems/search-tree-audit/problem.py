"""Is a binary tree a strict BST? Random trees never are, so repair() relabels many
of them in order (a valid BST) and plants a violation in some: a deep one that every
parent-child pair hides, or an equal value."""

from shapes.registry import BinaryTree, Int
from shapes.trees import in_order, parse, path_structure, serialize

N, LO, HI = 10**4, -2**31, 2**31 - 1
# Share of inputs repair() turns into valid search trees; tuned for 7 true / 7 false.
VALID_SHARE = 0.55
COMPARATOR = "exact"
PRIMARY = "root"
PARAMS = {"root": BinaryTree(Int(LO, HI), nodes=(1, N))}
SKIP = {"no_answer": "every tree either is a search tree or is not"}


def is_valid(args):
    return True  # the shape already enforces node count and value range


def is_small(args):
    return len(parse(args[0])[0]) <= 10


def relabelled(tree, rng):
    """Same shape, distinct sorted values assigned in order: a valid search tree."""
    vals, left, right = parse(tree)
    labels = sorted(rng.sample(range(LO, HI), len(vals))) if len(vals) > 20 else sorted(
        rng.sample(range(-50, 50), len(vals)))
    out = [0] * len(vals)
    for value, node in zip(labels, in_order(left, right), strict=True):
        out[node] = value
    return out, left, right


def deep_violation(vals, left, right, rng):
    """Copy a value from far up into a node deeper down, so the node still looks fine
    next to its parent but breaks an ancestor's bound (or ties with it)."""
    order = in_order(left, right)
    if len(order) < 3:
        return vals
    i = rng.randrange(1, len(order) - 1)
    out = list(vals)
    out[order[i]] = out[order[rng.choice([0, len(order) - 1, i - 1, i + 1])]]
    return out


def repair(args, rng):
    vals, left, right = relabelled(args[0], rng)
    roll = rng.random()
    if roll < VALID_SHARE:
        return [serialize(vals, left, right)]
    if roll < VALID_SHARE + 0.35:
        return [serialize(deep_violation(vals, left, right, rng), left, right)]
    return [args[0]]


def special(category, rng):
    if category == "boundary_answer":
        # A valid 10**4-deep zigzag search tree using the extreme values -2**31 and
        # 2**31 - 1: integer sentinels and checking whole subtrees per node both fail.
        left, right = path_structure(N, rng, "zigzag")
        vals, left, right = relabelled(serialize([0] * N, left, right), rng)
        order = in_order(left, right)
        vals[order[0]], vals[order[-1]] = LO, HI
        return [serialize(vals, left, right)]
    if category == "anti_greedy":
        # Every parent-child pair is in order, but a grandchild crosses its grandparent.
        n = rng.randint(200, 2000)
        left, right = path_structure(n, rng, "zigzag")
        vals, left, right = relabelled(serialize([0] * n, left, right), rng)
        return [serialize(deep_violation(vals, left, right, rng), left, right)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[8, 3, 10, 1, 6, None, 14]],
    [[6, 3, 9, None, 7]],
    [[4, 4]],
]
