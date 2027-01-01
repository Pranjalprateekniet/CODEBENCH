"""Values of all nodes exactly k edges from the target node (any order). repair()
makes ids distinct, picks the target from the tree and keeps k mostly small."""

from shapes.registry import BinaryTree, Int
from shapes.trees import parse, path_structure, serialize

N, V = 10**4, 10**5
COMPARATOR = "unordered"
PRIMARY = "root"
PARAMS = {"root": BinaryTree(Int(0, V), nodes=(1, N)), "target": Int(0, V), "k": Int(0, N)}


def is_valid(args):
    root, target, _ = args
    vals = parse(root)[0]
    return len(set(vals)) == len(vals) and target in vals


def is_small(args):
    return len(parse(args[0])[0]) <= 10


def distinct(vals, rng):
    used, out = set(), []
    pool = range(0, 50) if len(vals) <= 10 else range(V + 1)
    for v in vals:
        while v in used:
            v = rng.choice(pool)
        used.add(v)
        out.append(v)
    return out


def repair(args, rng):
    vals, left, right = parse(args[0])
    vals = distinct(vals, rng)
    k = rng.choice([0, 1, 2, rng.randint(0, 10), rng.randint(0, 50), args[2]])
    return [serialize(vals, left, right), rng.choice(vals), k]


def special(category, rng):
    if category == "no_answer":
        # k beyond every distance from the target: nobody qualifies.
        vals, left, right = parse(PARAMS["root"].generate("random_a", rng))
        vals = distinct(vals, rng)
        return [serialize(vals, left, right), vals[0], N]
    if category == "boundary_answer":
        # A 10**4-deep zigzag path, target at the bottom, k = n - 1: the answer is the
        # root, found by walking up through every ancestor. Measuring every node's
        # distance with its own search costs n^2.
        left, right = path_structure(N, rng, "zigzag")
        vals = rng.sample(range(V + 1), N)
        return [serialize(vals, left, right), vals[-1], N - 1]
    if category == "anti_greedy":
        # Target deep in a complete tree: most answers lie above it or in other
        # branches, not among its own descendants.
        vals, left, right = parse(PARAMS["root"].generate("max_values", rng))
        vals = distinct(vals, rng)
        target = vals[rng.randrange(len(vals) // 4, len(vals) // 2)]
        return [serialize(vals, left, right), target, rng.randint(2, 6)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[3, 5, 1, 6, 2, None, None, None, None, 7], 5, 2],
    [[4, 9], 9, 0],
    [[1, 2], 1, 3],
]
