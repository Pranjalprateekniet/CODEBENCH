"""Can index 0 reach the last index with jumps of up to pads[i]? Random large values
nearly always reach, so repair() shrinks the values (mod a small number) and sprinkles
dead ends, giving a mix of reachable and blocked rows."""

from shapes.registry import Array, Int

N, V = 5 * 10**4, 10**5
MAX_N = 5000  # keeps the bundle small; max_worst_case and specials still use 5 * 10**4
# Share of inputs repair() rescales; chosen so the 14 answers split 7 true / 7 false.
SHRINK_SHARE = 0.5
COMPARATOR = "exact"
PRIMARY = "pads"
PARAMS = {"pads": Array(Int(0, V, small=(0, 3)), length=(1, N), max_n=MAX_N)}


def is_valid(args):
    return True  # the shape already enforces length and range


def repair(args, rng):
    (pads,) = args
    if rng.random() >= SHRINK_SHARE:
        return [pads]
    m = rng.choice([2, 3, 4, 6])
    return [[v % m for v in pads]]


def special(category, rng):
    if category == "no_answer":
        # Hops that all land on one dead-end pad.
        n = rng.randint(1000, 5000)
        wall = n // 2
        pads = [max(1, min(wall - i, rng.randint(1, 5))) for i in range(wall)] + [0]
        return [pads + [rng.randint(0, 5) for _ in range(n - wall - 1)]]
    if category == "boundary_answer":
        # Full length, huge hops everywhere: marking every pad each hop reaches costs
        # n * hop length.
        return [[V] * N]
    if category == "anti_greedy":
        # Always taking the longest hop lands on dead ends; a shorter hop gets through.
        unit = [3, 1, 2, 0]  # from 0: hop 3 -> dead end; hop 2 -> pad 2 -> pad 4
        return [unit * rng.randint(200, 1000) + [0]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[2, 0, 3, 0, 1]],
    [[1, 1, 0, 2]],
    [[0]],
]
