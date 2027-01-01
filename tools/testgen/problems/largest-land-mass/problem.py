"""Area of the largest 4-connected group of 1-cells. No guarantees beyond the shape."""

from shapes.registry import Grid

SIDE = 200
COMPARATOR = "exact"
PRIMARY = "grid"
PARAMS = {"grid": Grid(rows=(1, SIDE), cols=(1, SIDE))}


def is_valid(args):
    return True  # the shape already enforces a rectangular 0/1 grid


def snake(rows, cols):
    """One winding land mass: deep for recursive flood fills, slow for quadratic ones."""
    grid = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        if r % 2 == 0:
            grid[r] = [1] * cols
        else:
            grid[r][cols - 1 if r % 4 == 1 else 0] = 1
    return grid


def special(category, rng):
    if category == "no_answer":
        rows, cols = rng.randint(10, SIDE), rng.randint(10, SIDE)
        return [[[0] * cols for _ in range(rows)]]
    if category == "boundary_answer":
        # All land: one mass covering the whole 200 x 200 grid.
        return [[[1] * SIDE for _ in range(SIDE)]]
    if category == "anti_greedy":
        # A snake plus a diagonal staircase of single cells: counting corner contact,
        # or totalling all land, both overshoot.
        grid = snake(SIDE // 2, SIDE)
        stairs = [[1 if c == r else 0 for c in range(SIDE)] for r in range(SIDE // 2 - 1)]
        return [grid + [[0] * SIDE] + stairs]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[[1, 1, 0, 0], [1, 1, 0, 1], [0, 0, 1, 1]]],
    [[[0, 0, 0]]],
    [[[1, 0], [0, 1]]],
]
