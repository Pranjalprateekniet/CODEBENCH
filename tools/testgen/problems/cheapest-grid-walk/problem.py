"""Minimum path sum moving right/down. No guarantees beyond the shape. The largest
answer is 399 * 200 = 79800."""

from shapes.registry import Int, Matrix

SIDE, V = 200, 200
COMPARATOR = "exact"
PRIMARY = "grid"
PARAMS = {"grid": Matrix(Int(0, V), rows=(1, SIDE), cols=(1, SIDE))}
SKIP = {"no_answer": "every grid has a walk"}


def is_valid(args):
    return True  # the shape already enforces a rectangular grid and value range


def special(category, rng):
    if category == "boundary_answer":
        # Every cell at the maximum cost on the full grid: 399 cells * 200. Trying every
        # walk is hopeless here.
        return [[[V] * SIDE for _ in range(SIDE)]]
    if category == "anti_greedy":
        # Cheap first steps lead into an expensive region; the best walk starts dearer.
        n = rng.randint(30, 120)
        grid = [[rng.randint(0, 5) for _ in range(n)] for _ in range(n)]
        for r in range(n):
            for c in range(n):
                if r < n // 2 and c > 0:
                    grid[r][c] = V if c > 1 else 0
        grid[1][0] = 20
        return [grid]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[[1, 3, 1], [4, 5, 1], [4, 2, 1]]],
    [[[7]]],
    [[[1, 2, 9], [3, 1, 1]]],
]
