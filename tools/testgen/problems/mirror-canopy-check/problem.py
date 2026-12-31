"""Is a binary tree its own mirror image? Random trees almost never are, so repair()
rebuilds many inputs as a root over half-tree + reflected copy (keeping the slot's
shape in the half), and nearly mirrors some."""

from shapes.registry import BinaryTree, Int
from shapes.trees import parse, path_structure, serialize

N = 10**4
# Share of inputs repair() mirrors; chosen so the 14 answers split 7 true / 7 false.
MIRROR_SHARE = 0.45
COMPARATOR = "exact"
PRIMARY = "root"
PARAMS = {"root": BinaryTree(Int(-100, 100), nodes=(1, N))}
SKIP = {"no_answer": "every tree is either a mirror or not"}
NO_TOO_SLOW = "every natural solution compares mirrored pairs once, O(n)"


def is_valid(args):
    return True  # the shape already enforces node count and value range


def is_small(args):
    return len([v for v in args[0] if v is not None]) <= 10


def join(top, half, reflect=True):
    """Root `top` over the half-tree (vals, left, right) and a copy of it on the right,
    reflected (or, with reflect=False, copied as is)."""
    vals, left, right = half
    k = len(vals)
    out_v, out_l, out_r = [top] + vals + vals, [-1] * (2 * k + 1), [-1] * (2 * k + 1)
    if k:
        out_l[0], out_r[0] = 1, 1 + k
    for i in range(k):
        a, b = (right[i], left[i]) if reflect else (left[i], right[i])
        out_l[1 + i] = 1 + left[i] if left[i] != -1 else -1
        out_r[1 + i] = 1 + right[i] if right[i] != -1 else -1
        out_l[1 + k + i] = 1 + k + a if a != -1 else -1
        out_r[1 + k + i] = 1 + k + b if b != -1 else -1
    return serialize(out_v, out_l, out_r)


def half_of(tree):
    """(top value, half): the half is the first (n - 1) // 2 nodes in level order, which
    always form a connected subtree; the next node's value becomes the new root."""
    vals, left, right = parse(tree)
    k = (len(vals) - 1) // 2
    cut = [[x if x < k else -1 for x in side[:k]] for side in (left, right)]
    return vals[k], (vals[:k], cut[0], cut[1])


def repair(args, rng):
    (tree,) = args
    roll = rng.random()
    if roll >= MIRROR_SHARE + 0.25 or len(parse(tree)[0]) < 3:  # needs a non-empty half
        return [tree]
    top, half = half_of(tree)
    mirror = join(top, half)
    if roll < MIRROR_SHARE:
        return [mirror]
    vals, left, right = parse(mirror)  # near miss: one value on the right side changed
    i = rng.randrange(1 + len(half[0]), len(vals))
    vals[i] = vals[i] + 1 if vals[i] < 100 else vals[i] - 1
    return [serialize(vals, left, right)]


def special(category, rng):
    if category == "boundary_answer":
        # The largest mirror: two reflected 4999-node zigzag arms under the root.
        k = (N - 1) // 2
        left, right = path_structure(k, rng, "zigzag")
        top = rng.randint(-100, 100)
        vals = [rng.randint(-100, 100) for _ in range(k)]
        return [join(top, (vals, left, right))]
    if category == "anti_greedy":
        # All codes equal and the right side copied without reflecting: every level
        # reads the same both ways, and left equals right, yet the shape is lopsided.
        k = rng.randint(200, 2000)
        left, right = path_structure(k, rng, "zigzag")
        right[0], left[0] = 1, -1  # make sure the half is not its own reflection
        return [join(5, ([5] * k, left, right), reflect=False)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[7, 4, 4, 1, None, None, 1]],
    [[6, 3, 3, 5, 2, 5, 2]],
    [[9]],
]
