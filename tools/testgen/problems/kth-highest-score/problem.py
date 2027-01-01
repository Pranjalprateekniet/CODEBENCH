"""k-th largest value counting duplicates. repair() pulls k into [1, n]."""

from shapes.registry import Array, Int

N, V = 10**5, 10**4
MAX_N = 5000  # keeps the bundle small; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "scores"
PARAMS = {"scores": Array(Int(-V, V), length=(1, N), max_n=MAX_N), "k": Int(1, N)}
SKIP = {"no_answer": "1 <= k <= n, so position k always exists"}


def is_valid(args):
    scores, k = args
    return k <= len(scores)


def repair(args, rng):
    scores, k = args
    n = len(scores)
    if k > n:
        k = rng.choice([1, n, rng.randint(1, n), n // 2 + 1])
    return [scores, k]


def special(category, rng):
    if category == "boundary_answer":
        # k = n at full length: the lowest score, and k rounds of "remove the maximum"
        # cost n^2.
        return [[rng.randint(-V, V) for _ in range(N)], N]
    if category == "anti_greedy":
        # Many tied scores at the top: counting distinct scores lands on a lower value.
        top = rng.randint(0, V)
        scores = [top] * rng.randint(50, 200) + [rng.randint(-V, top - 1) for _ in range(3000)]
        rng.shuffle(scores)
        return [scores, rng.randint(2, 40)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[7, 2, 9, 4], 2],
    [[5], 1],
    [[3, 3, 1, 3], 3],
]
