"""Max water between two walls: (j - i) * min(h[i], h[j]). No guarantees beyond the shape."""

from shapes.registry import Array, Int

HMAX = 10**4
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "heights"
HEIGHTS = Array(Int(0, HMAX), length=(2, 10**5), max_n=MAX_N)
PARAMS = {"heights": HEIGHTS}
SKIP = {"no_answer": "any two walls hold some (possibly zero) water"}


def is_valid(args):
    return True  # the shape already enforces length and height range


def special(category, rng):
    if category == "boundary_answer":
        # Full width at full height: 10**4 * (10**5 - 1), close to the 32-bit limit.
        heights = [rng.randint(0, HMAX) for _ in range(10**5)]
        heights[0] = heights[-1] = HMAX
        return [heights]
    if category == "anti_greedy":
        # Short outer walls, two tall walls inside: the widest pair is not the best one.
        n = rng.randint(200, 2000)
        heights = [rng.randint(0, 100) for _ in range(n)]
        heights[0], heights[-1] = 1, 1
        i, j = rng.randint(1, n // 4), rng.randint(3 * n // 4, n - 2)
        heights[i], heights[j] = rng.randint(HMAX // 2, HMAX), rng.randint(HMAX // 2, HMAX)
        return [heights]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 8, 6, 2, 5, 4, 8, 3, 7]],
    [[1, 1]],
    [[4, 3, 2, 1, 4]],
]
