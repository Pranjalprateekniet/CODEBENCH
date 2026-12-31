"""Shortest contiguous run with sum >= target (positive values), or 0. repair() sets
the target relative to the array's total so answers spread over short, long and 0."""

from shapes.registry import Array, Int

N, V, T = 10**5, 10**4, 10**9
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "donations"
PARAMS = {"target": Int(1, T), "donations": Array(Int(1, V), length=(1, N), max_n=MAX_N)}


def is_valid(args):
    return True  # the shapes already enforce the ranges


def repair(args, rng):
    _, donations = args
    total = sum(donations)
    roll = rng.random()
    if roll < 0.15 and total < T:
        target = total + rng.randint(1, 100)       # unreachable: answer 0
    elif roll < 0.3:
        target = total                             # needs (nearly) every day
    else:
        target = max(1, int(total * rng.choice([0.001, 0.01, 0.1, 0.3, 0.6])))
    return [min(T, target), donations]


def special(category, rng):
    if category == "no_answer":
        donations = [rng.randint(1, V) for _ in range(rng.randint(100, 5000))]
        return [sum(donations) + 1, donations]
    if category == "boundary_answer":
        # Full length, target equal to the total: the only run is all 10**5 days.
        donations = [rng.randint(1, V) for _ in range(N)]
        return [min(T, sum(donations)), donations]
    if category == "anti_greedy":
        # Many small days, then one huge day that alone reaches the target: the window
        # must shrink many steps at once, not just one per new day.
        small = [1] * rng.randint(1000, 5000)
        return [V, small + [V] + small]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [9, [1, 4, 4, 2, 3]],
    [5, [1, 1, 1]],
    [6, [2, 6, 1]],
]
