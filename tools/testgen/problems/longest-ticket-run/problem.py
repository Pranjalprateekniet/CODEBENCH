"""Longest run of consecutive integers in an unordered array (duplicates count once).
Random large values almost never form runs, so repair() writes runs of varied lengths
over random positions."""

from shapes.registry import Array, Int

N, V = 5 * 10**4, 10**9
MAX_N = 5000  # keeps the bundle small; max_worst_case still uses n = 5 * 10**4
COMPARATOR = "exact"
PRIMARY = "tickets"
PARAMS = {"tickets": Array(Int(-V, V), length=(0, N), max_n=MAX_N)}
SKIP = {"no_answer": "every drum has a longest run (0 when empty)"}


def is_valid(args):
    return True  # the shape already enforces length and range


def repair(args, rng):
    (tickets,) = args
    if len(tickets) < 2 or rng.random() < 0.25:
        return [tickets]
    out = list(tickets)
    for _ in range(rng.randint(1, 3)):
        length = rng.randint(2, max(2, len(out) // rng.choice([2, 5, 20])))
        start = rng.randint(-V, V - length)
        spots = rng.sample(range(len(out)), min(length, len(out)))
        for v, i in zip(range(start, start + length), spots):
            out[i] = v
    return [out]


def special(category, rng):
    if category == "boundary_answer":
        # A full-length shuffled run: answer 5 * 10**4. Walking up from every number (not
        # only from run starts) costs n^2 here.
        start = rng.randint(-V, V - N)
        tickets = list(range(start, start + N))
        rng.shuffle(tickets)
        return [tickets]
    if category == "anti_greedy":
        # Runs with many duplicates: sorting and counting neighbours breaks on repeats.
        start = rng.randint(-V, V - 3000)
        values = range(start, start + rng.randint(500, 2000))
        tickets = [v for v in values for _ in range(rng.randint(1, 3))]
        rng.shuffle(tickets)
        return [tickets]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[15, 6, 30, 3, 5, 4]],
    [[7, 7, 7]],
    [[5, 3, 4, 4, -1]],
]
