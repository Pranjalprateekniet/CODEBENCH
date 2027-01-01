"""Smallest pace p with sum(ceil(t / p)) <= hours (binary search on the answer).
repair() keeps hours >= len(trees) (the guarantee) and spreads it from tight to loose.
At pace 1 the hour total reaches 10**13, past int: Java/C++ need 64-bit sums."""

from shapes.registry import Array, Int

N, V, H = 10**4, 10**9, 10**9
COMPARATOR = "exact"
PRIMARY = "trees"
PARAMS = {"trees": Array(Int(1, V, small=(1, 60)), length=(1, N)), "hours": Int(1, H)}
SKIP = {"no_answer": "hours >= trees.length, so a pace always exists"}


def is_valid(args):
    trees, hours = args
    return hours >= len(trees)


def is_small(args):
    # The brute force tries every pace from 1 up, so the trees must be small too.
    return len(args[0]) <= 10 and max(args[0]) <= 1000


def repair(args, rng):
    trees, hours = args
    n = len(trees)
    hours = rng.choice([n, n + rng.randint(0, n), n * rng.randint(2, 10), rng.randint(n, H)])
    return [trees, min(H, hours)]


def special(category, rng):
    if category == "boundary_answer":
        # hours equal to the number of trees: the pace must be the largest tree.
        trees = [rng.randint(1, V) for _ in range(N)]
        return [trees, N]
    if category == "anti_greedy":
        # Big trees and generous hours: floor division undercounts the hours needed,
        # and the average sum / hours is far below the true answer.
        trees = [rng.randint(V // 2, V) for _ in range(rng.randint(100, 1000))]
        return [trees, len(trees) * rng.randint(2, 7) + 1]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[4, 9, 13], 6],
    [[10], 3],
    [[1, 1, 1, 1], 4],
]
