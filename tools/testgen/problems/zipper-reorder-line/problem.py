"""Reorder L0, Ln, L1, Ln-1, ... No guarantees beyond the shape."""

from shapes.registry import Int, LinkedList

N = 5 * 10**4
MAX_N = 5000  # input and output are both lists; max_worst_case still uses 5 * 10**4
COMPARATOR = "exact"
PRIMARY = "head"
PARAMS = {"head": LinkedList(Int(1, 1000), length=(1, N), max_n=MAX_N)}
SKIP = {
    "no_answer": "every list has a zipper order",
    "boundary_answer": "covered by max_worst_case: the longest list",
}


def is_valid(args):
    return True  # the shape already enforces length and range


def special(category, rng):
    if category == "anti_greedy":
        # Odd length, mostly distinct values: misplacing the middle node, or not
        # reversing the second half, shows up immediately.
        n = rng.randint(500, 2500) * 2 + 1
        head = rng.sample(range(1, 1001), min(n, 1000))
        return [head + [rng.randint(1, 1000) for _ in range(max(0, n - 1000))]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 2, 3, 4, 5]],
    [[7, 8]],
    [[4, 1, 6, 2]],
]
