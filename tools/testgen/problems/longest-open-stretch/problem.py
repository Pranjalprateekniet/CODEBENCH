"""Longest window with at most k zeros in a 0/1 array. repair() pulls k into
[0, n], usually small, so the answer is not just the whole array."""

from shapes.registry import Array, Int

N = 10**5
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "fronts"
PARAMS = {"fronts": Array(Int(0, 1), length=(1, N), max_n=MAX_N), "k": Int(0, N)}
SKIP = {"no_answer": "every row has a longest run (0 when all shuttered and k = 0)"}


def is_valid(args):
    fronts, k = args
    return k <= len(fronts)


def repair(args, rng):
    fronts, k = args
    n = len(fronts)
    choices = [0, 1, rng.randint(0, 10), rng.randint(0, max(0, n // 20)), k]
    return [fronts, min(n, rng.choice(choices))]


def special(category, rng):
    if category == "boundary_answer":
        # k covers every shuttered front at full length: the answer is n.
        fronts = [rng.randint(0, 1) for _ in range(N)]
        return [fronts, fronts.count(0)]
    if category == "anti_greedy":
        # Many short open runs split by single shutters, and one long run far away:
        # adding k to the longest run, or reopening the first k shutters, falls short.
        out = []
        for _ in range(rng.randint(300, 1500)):
            out += [1] * rng.randint(1, 5) + [0]
        out += [0] * 50 + [1] * rng.randint(20, 60)
        return [out, rng.randint(5, 30)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 1, 0, 0, 1, 1, 0], 2],
    [[0, 0], 0],
    [[1, 0, 1, 1, 0, 1], 0],
]
