"""Shortest 8-directional path from top-left to bottom-right in a 0/1 square grid, in
cells, or -1. repair() crops to a square, thins out the walls and clears the corners
in most inputs, so the answer is not almost always -1."""

from shapes.registry import Grid

SIDE = 200
# Share of inputs repair() opens up; tuned so no answer takes more than half the slots.
OPEN_SHARE = 0.7
COMPARATOR = "exact"
PRIMARY = "grid"
PARAMS = {"grid": Grid(rows=(1, SIDE), cols=(1, SIDE))}


def is_valid(args):
    (grid,) = args
    return all(len(row) == len(grid) for row in grid)


def repair(args, rng):
    (grid,) = args
    n = max(len(grid), len(grid[0]))  # pad to a square with random cells
    grid = [[grid[r][c] if r < len(grid) and c < len(grid[0]) else rng.randint(0, 1)
             for c in range(n)] for r in range(n)]
    if rng.random() < OPEN_SHARE:
        keep = rng.choice([0.1, 0.3, 0.45])  # chance a wall survives
        grid = [[1 if v and rng.random() < keep else 0 for v in row] for row in grid]
        grid[0][0] = grid[-1][-1] = 0
    return [grid]


def snake(n):
    """A one-cell-wide open path winding through walls: the shortest route is long."""
    grid = [[1] * n for _ in range(n)]
    for r in range(0, n, 2):
        grid[r] = [0] * n
        if r + 1 < n:
            grid[r + 1][n - 1 if r % 4 == 0 else 0] = 0
    grid[-1] = [0] * n
    return grid


def special(category, rng):
    if category == "no_answer":
        # A full wall across the middle (diagonal gaps included): -1.
        n = rng.randint(20, 100)
        grid = [[0] * n for _ in range(n)]
        grid[n // 2] = [1] * n
        return [grid]
    if category == "boundary_answer":
        # The longest shortest route: a full-size snake, ~2 * 10**4 cells. Relaxing every
        # cell until nothing changes costs cells * route length.
        return [snake(SIDE)]
    if category == "anti_greedy":
        # Open courtyard with a few walls: the diagonal route is much shorter than any
        # route using only side steps.
        n = rng.randint(50, 150)
        grid = [[1 if rng.random() < 0.1 else 0 for _ in range(n)] for _ in range(n)]
        for i in range(n):
            grid[i][i] = 0
        return [grid]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[[0, 0, 1, 0], [1, 1, 0, 1], [1, 1, 0, 0], [1, 1, 1, 0]]],
    [[[1, 0], [0, 0]]],
    [[[0]]],
]
