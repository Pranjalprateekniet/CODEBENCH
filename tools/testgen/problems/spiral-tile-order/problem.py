"""Spiral traversal of a matrix. No guarantees beyond the shape."""

from shapes.registry import Int, Matrix

SIDE = 200
COMPARATOR = "exact"
PRIMARY = "matrix"
PARAMS = {"matrix": Matrix(Int(-1000, 1000), rows=(1, SIDE), cols=(1, SIDE))}
SKIP = {"no_answer": "every matrix has a spiral order"}
NO_TOO_SLOW = "the answer has m * n values, and even peel-and-rotate methods stay fast at 200 x 200"


def is_valid(args):
    return True  # the shape already enforces a rectangular grid and value range


def special(category, rng):
    if category == "boundary_answer":
        # A single tall column: the spiral is just "down".
        return [[[rng.randint(-1000, 1000)] for _ in range(SIDE)]]
    if category == "anti_greedy":
        # Three rows: the last lap is a single middle row, where walking "left" and
        # "up" again would visit tiles twice.
        cols = rng.randint(50, SIDE)
        return [[[rng.randint(-1000, 1000) for _ in range(cols)] for _ in range(3)]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[[1, 2, 3], [4, 5, 6]]],
    [[[7]]],
    [[[1, 2], [3, 4], [5, 6]]],
]
