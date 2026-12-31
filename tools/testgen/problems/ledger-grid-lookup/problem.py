"""Is target in a matrix that is strictly increasing in row-major order?
repair() sorts the values (distinct, row-major) and makes about half the targets present."""

from shapes.registry import Int, Matrix

SIDE, V = 100, 10**9
# Share of present targets; chosen so the 14 answers split 7 true / 7 false.
PRESENT_SHARE = 0.6
COMPARATOR = "exact"
PRIMARY = "grid"
PARAMS = {"grid": Matrix(Int(-V, V), rows=(1, SIDE), cols=(1, SIDE)), "target": Int(-V, V)}
NO_TOO_SLOW = "an O(m * n) scan cannot be told apart from O(log): reading the grid is O(m * n)"


def is_valid(args):
    grid, _ = args
    flat = [v for row in grid for v in row]
    return all(a < b for a, b in zip(flat, flat[1:]))


def ordered(grid, rng):
    """The same shape filled with distinct sorted values (row-major)."""
    rows, cols = len(grid), len(grid[0])
    flat = sorted(set(v for row in grid for v in row))
    while len(flat) < rows * cols:  # repeats removed: top up with fresh values
        flat = sorted(set(flat) | {rng.randint(-V, V)})
    return [flat[r * cols:(r + 1) * cols] for r in range(rows)]


def repair(args, rng):
    grid, target = args
    grid = ordered(grid, rng)
    flat = [v for row in grid for v in row]
    if rng.random() < PRESENT_SHARE:
        target = rng.choice(flat)
    elif rng.random() < 0.6:
        target = max(-V, min(V, rng.choice(flat) + rng.choice([-1, 1])))
        if target in set(flat):
            target = rng.randint(-V, V)
    return [grid, target]


def special(category, rng):
    if category == "no_answer":
        # Target between the last value of one row and the first of the next.
        grid = ordered([[0] * 40 for _ in range(30)], rng)
        r = rng.randrange(29)
        if grid[r + 1][0] - grid[r][-1] < 2:
            grid[r + 1] = [v + 2 for v in grid[r + 1]]
            for k in range(r + 2, 30):
                grid[k] = [v + 2 for v in grid[k]]
        return [grid, grid[r][-1] + 1]
    if category == "boundary_answer":
        # A wide, short grid (2 x 100) with the target in the last cell: index maths
        # that divides by the row count instead of the column count goes wrong.
        grid = ordered([[0] * SIDE for _ in range(2)], rng)
        return [grid, grid[-1][-1]]
    if category == "anti_greedy":
        # Target in the first column of a later row: searching only within the row
        # picked by the first column must include that row.
        grid = ordered([[0] * 7 for _ in range(60)], rng)
        return [grid, grid[rng.randrange(1, 60)][0]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[[2, 5, 8], [11, 14, 20], [23, 40, 41]], 14],
    [[[2, 5, 8], [11, 14, 20], [23, 40, 41]], 9],
    [[[-3]], -3],
]
