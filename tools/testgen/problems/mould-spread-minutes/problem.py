"""Minutes for multi-source BFS from the 2-cells to cover every 1-cell, or -1.
Random grids nearly always strand a fresh loaf (-1), so repair() empties the stranded
fresh cells in most inputs."""

from collections import deque

from shapes.registry import Grid

SIDE = 200
COMPARATOR = "exact"
PRIMARY = "grid"
PARAMS = {"grid": Grid(rows=(1, SIDE), cols=(1, SIDE), cells=(0, 2))}


def is_valid(args):
    return True  # the shape already enforces a rectangular 0/1/2 grid


def reached(grid):
    """Set of cells the mould ever reaches (BFS from every mouldy loaf)."""
    rows, cols = len(grid), len(grid[0])
    seen = {(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == 2}
    queue = deque(seen)
    while queue:
        r, c = queue.popleft()
        for y, x in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= y < rows and 0 <= x < cols and grid[y][x] == 1 and (y, x) not in seen:
                seen.add((y, x))
                queue.append((y, x))
    return seen


def repair(args, rng):
    (grid,) = args
    if rng.random() < 0.3:
        return [grid]
    seen = reached(grid)
    return [[[0 if v == 1 and (r, c) not in seen else v for c, v in enumerate(row)]
             for r, row in enumerate(grid)]]


def snake(rows, cols):
    """Fresh loaves in one winding path with mould at its start: minutes ~ rows*cols/2."""
    grid = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        if r % 2 == 0:
            grid[r] = [1] * cols
        else:
            grid[r][cols - 1 if r % 4 == 1 else 0] = 1
    grid[0][0] = 2
    return grid


def special(category, rng):
    if category == "no_answer":
        # One fresh loaf walled in by empty slots: -1.
        grid = [[rng.choice([1, 2]) for _ in range(30)] for _ in range(30)]
        for r, c in ((14, 15), (16, 15), (15, 14), (15, 16)):
            grid[r][c] = 0
        grid[15][15] = 1
        return [grid]
    if category == "boundary_answer":
        # The longest spread: a full-size snake, ~2 * 10**4 minutes. Re-scanning the
        # whole grid each minute costs minutes * cells.
        return [snake(SIDE, SIDE)]
    if category == "anti_greedy":
        # A long row with mould at both ends: the spread runs from both sides at once.
        n = rng.randint(100, SIDE)
        row = [2] + [1] * (n - 2) + [2]
        return [[row, [0] * n]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[[1, 1, 0], [0, 1, 2], [1, 1, 1]]],
    [[[0, 2]]],
    [[[1, 0, 2]]],
]
