"""Maximum sum of non-adjacent elements. No guarantees beyond the shape.
The largest answer is ceil(10**5 / 2) * 10**4 = 5 * 10**8, inside int."""

from shapes.registry import Array, Int

N, V = 10**5, 10**4
MAX_N = 5000  # keeps the bundle small; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "footfall"
PARAMS = {"footfall": Array(Int(0, V, small=(0, 20)), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "renting nothing is allowed, so there is always an answer"}


def is_valid(args):
    return True  # the shape already enforces length and range


def special(category, rng):
    if category == "boundary_answer":
        # Every stall at the maximum, odd full-length row: 50001 * 10**4.
        return [[V] * (N - 1)]
    if category == "anti_greedy":
        # Blocks like 5, 1, 1, 5: neither "all even positions" nor "all odd positions"
        # nor "take the biggest stall first" finds the best plan.
        out = []
        for _ in range(rng.randint(300, 1500)):
            a, b = rng.randint(V // 2, V), rng.randint(0, V // 10)
            out += rng.choice([[a, b, b, a], [b, a, a + 1, b], [a, a, b]])
        return [out]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[4, 1, 2, 7, 5, 3, 1]],
    [[9]],
    [[5, 1, 1, 5]],
]
