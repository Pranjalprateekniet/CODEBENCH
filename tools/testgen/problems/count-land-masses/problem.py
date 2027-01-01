"""Count 4-connected groups of 1-cells in a 0/1 grid. No guarantees beyond the shape.

Side 200 (not larger) keeps the six full-size grids under ~0.7 MB of JSON."""

from shapes.registry import Grid

SIDE = 200
COMPARATOR = "exact"
PRIMARY = "grid"
PARAMS = {"grid": Grid(rows=(1, SIDE), cols=(1, SIDE))}


def is_valid(args):
    return True  # the shape already enforces a rectangular 0/1 grid


def snake(rows, cols):
    """One land mass winding back and forth: full rows joined at alternating ends.
    Deep enough to break recursive flood fills and to time out quadratic ones."""
    grid = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        if r % 2 == 0:
            grid[r] = [1] * cols
        else:
            grid[r][cols - 1 if r % 4 == 1 else 0] = 1
    return grid


def special(category, rng):
    if category == "no_answer":
        # All water: the answer is 0.
        rows, cols = rng.randint(20, SIDE), rng.randint(20, SIDE)
        return [[[0] * cols for _ in range(rows)]]
    if category == "boundary_answer":
        # Checkerboard: every land cell is its own mass, the most a grid can hold.
        return [[[(r + c + 1) % 2 for c in range(SIDE)] for r in range(SIDE)]]
    if category == "anti_greedy":
        # A single snake: looking only up and left counts every full row separately.
        return [snake(SIDE, SIDE)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[[1, 1, 0, 0], [0, 1, 0, 1], [1, 0, 0, 1]]],
    [[[0, 0], [0, 0]]],
    [[[1, 0, 1], [1, 1, 1], [0, 0, 0]]],
]
