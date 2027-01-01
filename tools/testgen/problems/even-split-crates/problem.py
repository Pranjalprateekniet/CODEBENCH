"""Can the array be split into two equal-sum parts (subset sum to total / 2)?
No guarantees. repair() evens out half the odd totals, and makes a share of inputs
even-sum but impossible (one huge crate), so "even total" alone is not the answer."""

from shapes.registry import Array, Int

N, V = 200, 100
# Share of inputs repair() leaves alone; tuned so the 14 answers split 7 / 7.
KEEP_SHARE = 0.6
COMPARATOR = "exact"
PRIMARY = "crates"
PARAMS = {"crates": Array(Int(1, V, small=(1, 12)), length=(1, N), medium=60)}
SKIP = {"no_answer": "every load either splits evenly or not"}


def is_valid(args):
    return True  # the shape already enforces length and range


def repair(args, rng):
    (crates,) = args
    if rng.random() < KEEP_SHARE or len(crates) < 3:
        if sum(crates) % 2 and rng.random() < 0.5:
            # An odd total is an easy "false"; make half of them even (usually splittable).
            crates = list(crates)
            i = rng.randrange(len(crates))
            crates[i] += 1 if crates[i] < V else -1
        return [crates]
    # Few small crates plus one big one, with an even total: no split exists.
    small = [rng.randint(1, 3) for _ in range(rng.randint(2, 10))]
    big = V if (sum(small) + V) % 2 == 0 else V - 1
    return [small + [big]]


def special(category, rng):
    if category == "boundary_answer":
        # 200 even crates with an even total whose half (201) is odd: no split exists,
        # and trying subsets recursively explores an astronomical tree.
        return [[2] * (N - 1) + [4]]
    if category == "anti_greedy":
        # Splits that need the smaller crates together: putting each crate on the
        # lighter truck, largest first, fails.
        unit = [3, 3, 2, 2, 2]
        return [unit * rng.randint(1, 30)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[3, 7, 4]],
    [[100, 1, 1, 2]],
    [[3, 3, 2, 2, 2]],
]
