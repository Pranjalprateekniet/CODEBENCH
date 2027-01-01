"""Length of the longest strictly increasing subsequence. No guarantees."""

from shapes.registry import Array, Int

N, V = 3 * 10**4, 10**9
MAX_N = 5000  # keeps the bundle small; max_worst_case still uses n = 3 * 10**4
COMPARATOR = "exact"
PRIMARY = "prices"
PARAMS = {"prices": Array(Int(-V, V), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every row allows at least one pick"}


def is_valid(args):
    return True  # the shape already enforces length and range


def special(category, rng):
    if category == "boundary_answer":
        # Strictly rising at full length: the answer is n, and the O(n^2) DP does
        # n^2 / 2 comparisons.
        return [sorted(rng.sample(range(-V, V), N))]
    if category == "anti_greedy":
        # An early very high price, many repeats, then a long rise from below: keeping
        # the first good-looking pick, or allowing equal prices, both go wrong.
        n = rng.randint(1000, 3000)
        rise = sorted(rng.sample(range(-10**6, 10**6), n))
        return [[V] + [rise[0]] * 50 + rise + [rng.randint(-V, V) for _ in range(n)]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[3, 1, 8, 2, 5]],
    [[4, 4, 4]],
    [[-1, 3, 4, 0, 5]],
]
