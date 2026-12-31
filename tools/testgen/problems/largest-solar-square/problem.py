"""Area of the largest all-1 square in a 0/1 grid. Half-full random grids only give
tiny squares, so repair() fills in many of the 0 cells of most inputs."""

from shapes.registry import Grid

SIDE = 200
COMPARATOR = "exact"
PRIMARY = "grid"
PARAMS = {"grid": Grid(rows=(1, SIDE), cols=(1, SIDE))}


def is_valid(args):
    return True  # the shape already enforces a rectangular 0/1 grid


def repair(args, rng):
    (grid,) = args
    fill = rng.choice([0.0, 0.5, 0.8, 0.9, 0.95])
    return [[[1 if v or rng.random() < fill else 0 for v in row] for row in grid]]


def special(category, rng):
    if category == "no_answer":
        # No usable cell at all: area 0.
        rows, cols = rng.randint(10, 50), rng.randint(10, SIDE)
        return [[[0] * cols for _ in range(rows)]]
    if category == "boundary_answer":
        # Every cell usable: a full 200 x 200 square. Growing a square from every cell
        # and re-checking it costs far more than the DP.
        return [[[1] * SIDE for _ in range(SIDE)]]
    if category == "anti_greedy":
        # Crosses of 1s with holes on the diagonal: up and left look long, but the
        # square stops at the hole.
        n = rng.randint(30, 120)
        grid = [[1] * n for _ in range(n)]
        for k in range(0, n, rng.randint(4, 9)):
            for d in range(n - k):
                grid[k + d][d] = 0
        return [grid]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[[1, 1, 0], [1, 1, 1], [0, 1, 1]]],
    [[[0]]],
    [[[1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 0]]],
]
