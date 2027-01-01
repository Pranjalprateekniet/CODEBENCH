"""Smallest capacity to ship weights in order within `days` trips (binary search on
the answer). repair() pulls days into [1, n] and spreads it from tight to loose."""

from shapes.registry import Array, Int

N, V = 5 * 10**4, 500
MAX_N = 5000  # keeps the bundle small; max_worst_case and specials still use 5 * 10**4
COMPARATOR = "exact"
PRIMARY = "weights"
PARAMS = {"weights": Array(Int(1, V), length=(1, N), max_n=MAX_N), "days": Int(1, N)}
SKIP = {"no_answer": "days >= 1, so some capacity always works (the total weight)"}


def is_valid(args):
    weights, days = args
    return days <= len(weights)


def repair(args, rng):
    weights, _ = args
    n = len(weights)
    return [weights, rng.choice([1, n, rng.randint(1, n), rng.randint(1, max(1, n // 50))])]


def special(category, rng):
    if category == "boundary_answer":
        # One day at full length: the answer is the total weight, and raising the
        # capacity one unit at a time from the heaviest parcel costs (total) * n.
        return [[rng.randint(1, V) for _ in range(N)], 1]
    if category == "anti_greedy":
        # Heavy parcels at the ends: the average load per day is far too small, and a
        # search starting below the heaviest parcel can "fit" a parcel that never fits.
        n = rng.randint(1000, 5000)
        weights = [V] + [rng.randint(1, 20) for _ in range(n - 2)] + [V]
        return [weights, rng.randint(n // 3, n // 2)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[3, 2, 2, 4, 1, 4], 3],
    [[5, 9, 1], 1],
    [[7, 2, 3], 3],
]
