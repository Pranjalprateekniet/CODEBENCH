"""Product of all elements except self, without division. The products must fit in
int, so repair() keeps the product of |non-zero values| <= 2**30 by turning values
that would exceed the budget into +1 / -1 (signs and zeros are kept)."""

from shapes.registry import Array, Int

N, V, BUDGET = 2 * 10**4, 30, 2**30
MAX_N = 2000  # input and output are both arrays; max_worst_case still uses n = 2 * 10**4
COMPARATOR = "exact"
PRIMARY = "tiles"
PARAMS = {"tiles": Array(Int(-V, V), length=(2, N), max_n=MAX_N)}
SKIP = {"no_answer": "every board has an answer"}


def is_valid(args):
    prod = 1
    for t in args[0]:
        prod *= abs(t) or 1
    return prod <= BUDGET


def within_budget(tiles, rng):
    prod = 1
    order = list(range(len(tiles)))
    rng.shuffle(order)  # spend the budget at random positions, not just the front
    out = list(tiles)
    for i in order:
        t = out[i]
        if t and prod * abs(t) > BUDGET:
            out[i] = 1 if t > 0 else -1
        elif t:
            prod *= abs(t)
    return out


def repair(args, rng):
    return [within_budget(args[0], rng)]


def special(category, rng):
    if category == "boundary_answer":
        # Full length, the product budget spent exactly (2**30), mostly +-1 elsewhere.
        tiles = [rng.choice([-1, 1]) for _ in range(N)]
        for i in rng.sample(range(N), 30):
            tiles[i] = rng.choice([-2, 2])
        return [tiles]
    if category == "anti_greedy":
        # Exactly one zero: dividing the total product by each tile breaks here.
        tiles = within_budget([rng.randint(-V, V) or 1 for _ in range(rng.randint(500, 3000))], rng)
        tiles[rng.randrange(len(tiles))] = 0
        return [tiles]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[2, 3, -1, 4]],
    [[0, 5]],
    [[1, 0, 2, 0]],
]
