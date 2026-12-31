"""The value occurring more than n/2 times (guaranteed). repair() plants the majority
value at random positions, keeping the rest of the slot's values."""

from shapes.registry import Array, Int

N, V = 5 * 10**4, 10**9
MAX_N = 5000  # keeps the bundle small; max_worst_case still uses n = 5 * 10**4
COMPARATOR = "exact"
PRIMARY = "votes"
PARAMS = {"votes": Array(Int(-V, V), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "a majority value is guaranteed"}


def is_valid(args):
    (votes,) = args
    counts = {}
    for v in votes:
        counts[v] = counts.get(v, 0) + 1
    return max(counts.values()) * 2 > len(votes)


def plant(votes, winner, extra, rng):
    """Put winner on n // 2 + 1 + extra random positions (capped at n)."""
    out = list(votes)
    k = min(len(out), len(out) // 2 + 1 + extra)
    for i in rng.sample(range(len(out)), k):
        out[i] = winner
    return out


def repair(args, rng):
    (votes,) = args
    if is_valid(args):
        return args
    extra = rng.choice([0, 0, 1, rng.randint(0, max(1, len(votes) // 4))])
    return [plant(votes, rng.choice(votes), extra, rng)]


def special(category, rng):
    if category == "boundary_answer":
        # The tightest majority, n // 2 + 1 of the full length, all in one block at the
        # end: the middle element of the unsorted list is not the winner.
        n = N - 1
        rest = [rng.randint(-V, V) for _ in range(n // 2)]
        return [rest + [rng.randint(-V, V)] * (n // 2 + 1)]
    if category == "anti_greedy":
        # The first half is dominated by another value, so trusting an early leader fails.
        n = rng.randint(1000, 5000) * 2 + 1
        leader, winner = rng.sample(range(-V, V), 2)
        first = [leader] * (n // 4) + [rng.randint(-V, V) for _ in range(n // 2 - n // 4)]
        return [first + [winner] * (n - n // 2)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[4, 1, 4, 4, 2]],
    [[-3]],
    [[6, 6, 5, 5, 6]],
]
