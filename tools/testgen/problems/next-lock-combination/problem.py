"""Next lexicographic permutation (with duplicates), wrapping to sorted. No guarantees."""

from shapes.registry import Array, Int

N = 5 * 10**4
MAX_N = 5000  # input and output are both arrays; max_worst_case still uses n = 5 * 10**4
COMPARATOR = "exact"
PRIMARY = "dials"
PARAMS = {"dials": Array(Int(0, 100, small=(0, 4)), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every arrangement has a next one (the last wraps to the first)"}


def is_valid(args):
    return True  # the shape already enforces length and range


def special(category, rng):
    if category == "boundary_answer":
        # The last arrangement at full length: the answer wraps to sorted order, and a
        # scan for a larger value right of every position costs n^2.
        return [sorted((rng.randint(0, 100) for _ in range(N)), reverse=True)]
    if category == "anti_greedy":
        # A pivot followed by a descending tail full of repeats: the swap must use the
        # smallest larger value (the rightmost copy), then the tail must be reversed.
        tail = sorted((rng.randint(0, 9) for _ in range(rng.randint(500, 3000))), reverse=True)
        pivot = rng.randint(1, 8)
        return [[rng.randint(0, 100) for _ in range(20)] + [pivot] + tail]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 3, 2]],
    [[5, 4, 4]],
    [[2, 2, 7, 1]],
]
