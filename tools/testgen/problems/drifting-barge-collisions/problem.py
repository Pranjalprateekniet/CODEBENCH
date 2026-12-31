"""Asteroid-style collisions resolved with a stack. Sizes are never 0, so repair()
replaces zeros with +-1."""

from shapes.registry import Array, Int

N, V = 10**5, 1000
MAX_N = 2 * 10**4  # input and output are both arrays; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "barges"
PARAMS = {"barges": Array(Int(-V, V), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every row settles into some (possibly empty) set of barges"}


def is_valid(args):
    return 0 not in args[0]


def repair(args, rng):
    return [[v if v else rng.choice([-1, 1]) for v in args[0]]]


def special(category, rng):
    if category == "boundary_answer":
        # Full length: every barge drifts east except a final giant drifting west, which
        # sinks them all one after another. Re-scanning for the next collision after each
        # sinking costs n^2.
        return [[rng.randint(1, V - 1) for _ in range(N - 1)] + [-V]]
    if category == "anti_greedy":
        # Westbound barges that sink several eastbound ones before sinking themselves,
        # plus equal-size pairs: one collision per barge is not enough.
        out = []
        for _ in range(rng.randint(300, 1500)):
            east = [rng.randint(1, 50) for _ in range(rng.randint(1, 6))]
            out += east + [-rng.choice([max(east), max(east) + 1, rng.randint(1, 60)])]
        return [out]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[6, 3, -4]],
    [[-2, 5]],
    [[7, -7, 1]],
]
