"""The single value in a sorted array where every other value appears twice.
repair() rebuilds each input as sorted pairs plus one single, using the slot's values."""

from shapes.registry import Array, Int

N, V = 5 * 10**4 - 1, 10**6  # odd
MAX_N = 5000  # keeps the bundle small; max_worst_case still uses n = 5 * 10**4 - 1
COMPARATOR = "exact"
PRIMARY = "tokens"
PARAMS = {"tokens": Array(Int(0, V), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "exactly one token is unpaired"}
NO_TOO_SLOW = "an O(n) scan cannot be told apart from O(log n): reading input is O(n)"


def is_valid(args):
    (tokens,) = args
    if len(tokens) % 2 == 0 or tokens != sorted(tokens):
        return False
    counts = {}
    for t in tokens:
        counts[t] = counts.get(t, 0) + 1
    return sorted(counts.values()).count(1) == 1 and all(c in (1, 2) for c in counts.values())


def build(values, rng, single_at=None):
    """Sorted pairs of distinct values with one of them left single."""
    values = sorted(set(values))
    i = rng.randrange(len(values)) if single_at is None else single_at % len(values)
    return [v for k, v in enumerate(values) for _ in range(1 if k == i else 2)]


def repair(args, rng):
    (tokens,) = args
    k = (len(tokens) + 1) // 2  # number of distinct values needed
    values = set(tokens)
    while len(values) < k:
        values.add(rng.randint(0, V))
    return [build(rng.sample(sorted(values), k), rng)]


def special(category, rng):
    if category == "boundary_answer":
        # Full length, the single is the very last value.
        return [build(rng.sample(range(V + 1), (N + 1) // 2), rng, single_at=-1)]
    if category == "anti_greedy":
        # The single sits just after the middle: a parity mistake in the binary search
        # sends it the wrong way, and "first value differing from its right neighbour"
        # stops at the end of an earlier pair.
        k = rng.randint(500, 5000)
        return [build(rng.sample(range(V + 1), k), rng, single_at=k // 2 + 1)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 1, 4, 6, 6]],
    [[3, 3, 5, 5, 8, 9, 9]],
    [[2, 7, 7]],
]
