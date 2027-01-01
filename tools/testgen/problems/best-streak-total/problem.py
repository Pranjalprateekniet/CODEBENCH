"""Maximum sum of a non-empty contiguous subarray. No guarantees beyond the shape.
The largest possible answer is 10**5 * 10**4 = 10**9, inside int."""

from shapes.registry import Array, Int

N, V = 10**5, 10**4
MAX_N = 5000  # keeps the bundle small; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "profits"
PARAMS = {"profits": Array(Int(-V, V), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every non-empty array has a best run"}


def is_valid(args):
    return True  # the shape already enforces length and range


def special(category, rng):
    if category == "boundary_answer":
        # Every day at the maximum profit, full length: the answer is 10**9.
        return [[V] * N]
    if category == "anti_greedy":
        # All days lose money: clamping the running sum at 0 reports 0, but the best
        # run is the single least negative day.
        return [[rng.randint(-V, -1) for _ in range(rng.randint(1000, 5000))]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[3, -5, 4, -1, 2, -6, 1]],
    [[-7]],
    [[-2, -3, -1]],
]
