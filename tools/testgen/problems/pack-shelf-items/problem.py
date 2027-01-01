"""Move every 0 to the back, keeping the other values in order. No guarantees.
Random values are almost never 0, so repair() empties a share of the slots."""

from shapes.registry import Array, Int

N, HI = 5 * 10**4, 10**5
MAX_N = 5000  # input and output are both arrays; max_worst_case still uses n = 5 * 10**4
COMPARATOR = "exact"
PRIMARY = "slots"
PARAMS = {"slots": Array(Int(-HI, HI), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every shelf can be packed"}


def is_valid(args):
    return True  # the shape already enforces length and range


def repair(args, rng):
    (slots,) = args
    # Empty a share of the slots: none, a few, about half, or most of them.
    share = rng.choice([0.0, 0.1, 0.5, 0.9])
    return [[0 if rng.random() < share else v for v in slots]]


def special(category, rng):
    if category == "boundary_answer":
        # Every slot empty except the last one: the item travels the whole shelf.
        slots = [0] * MAX_N
        slots[-1] = rng.choice([-HI, HI, rng.randint(1, HI)])
        return [slots]
    if category == "anti_greedy":
        # Empties and items alternate: swapping an empty slot with the back of the
        # shelf (instead of shifting) scrambles the item order.
        n = rng.randint(1000, 5000)
        return [[0 if i % 2 == 0 else rng.randint(1, HI) for i in range(n)]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[0, 5, 0, 3, 8]],
    [[7]],
    [[0, 0, -4]],
]
