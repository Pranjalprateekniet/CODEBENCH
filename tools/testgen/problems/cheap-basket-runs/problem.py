"""Number of contiguous subarrays with product < k. The count is at most
n(n+1)/2 ~ 4.5 * 10**8 at n = 3 * 10**4, inside int. Random prices make products
huge, so repair() keeps many prices small."""

from shapes.registry import Array, Int

N, V, K = 3 * 10**4, 1000, 10**6
MAX_N = 5000  # keeps the bundle small; max_worst_case and specials still use 3 * 10**4
COMPARATOR = "exact"
PRIMARY = "prices"
PARAMS = {"prices": Array(Int(1, V, small=(1, 6)), length=(1, N), max_n=MAX_N), "k": Int(0, K)}


def is_valid(args):
    return True  # the shapes already enforce the ranges


def repair(args, rng):
    prices, k = args
    if rng.random() < 0.7:
        cap = rng.choice([2, 3, 10, 50])
        prices = [1 + (p - 1) % cap for p in prices]
    return [prices, rng.choice([k, rng.randint(2, 100), rng.randint(100, 10**4), K])]


def special(category, rng):
    if category == "no_answer":
        # k <= 1: no product of positive integers is below it.
        return [[rng.randint(1, V) for _ in range(rng.randint(100, 3000))], rng.choice([0, 1])]
    if category == "boundary_answer":
        # All prices 1 at full length: every one of n(n+1)/2 runs costs 1 < k, and an
        # O(n^2) count never gets to stop early.
        return [[1] * N, rng.randint(2, K)]
    if category == "anti_greedy":
        # Products landing exactly on k: "<= k" counts them wrongly.
        k = rng.choice([12, 24, 36, 60])
        return [[rng.choice([1, 2, 3, 4, 6]) for _ in range(rng.randint(1000, 5000))], k]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[10, 5, 2, 6], 100],
    [[1, 2, 3], 0],
    [[2, 2, 3], 6],
]
