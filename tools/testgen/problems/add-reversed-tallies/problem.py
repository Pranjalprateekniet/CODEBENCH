"""Add two non-negative numbers stored as reversed digit lists. repair() removes
leading zeros (the last node), which the format forbids."""

from shapes.registry import Int, LinkedList

N = 10**4
COMPARATOR = "exact"
PRIMARY = "first"
PARAMS = {
    "first": LinkedList(Int(0, 9), length=(1, N), max_n=5000),
    "second": LinkedList(Int(0, 9), length=(1, N)),
}
SKIP = {"no_answer": "every pair of tallies has a sum"}
NO_TOO_SLOW = "one O(n) digit walk is the natural solution; nothing slower is reasonable"


def is_valid(args):
    return all(d[-1] != 0 or d == [0] for d in args)


def trimmed(digits, rng):
    if digits[-1] == 0 and len(digits) > 1:
        return digits[:-1] + [rng.randint(1, 9)]
    return digits


def repair(args, rng):
    return [trimmed(d, rng) for d in args]


def special(category, rng):
    if category == "boundary_answer":
        # 99...9 (full length) + 1: the carry ripples through every digit.
        return [[9] * N, [1]]
    if category == "anti_greedy":
        # Very different lengths, more than 4300 digits: converting to a Python int
        # hits the default digit limit, and stopping at the shorter list drops digits.
        long_ = [rng.randint(0, 9) for _ in range(rng.randint(5000, N - 1))] + [rng.randint(1, 9)]
        return [[rng.randint(0, 9) for _ in range(50)] + [rng.randint(1, 9)], long_]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 8], [9, 1]],
    [[0], [0]],
    [[9, 9, 9], [1]],
]
