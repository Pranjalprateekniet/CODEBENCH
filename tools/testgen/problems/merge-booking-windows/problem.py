"""Merge overlapping or touching closed intervals; answer flattened to int[] because
the Java/C++ harness cannot return int[][]. No guarantees beyond the shape."""

from shapes.registry import Int, Intervals

HI = 10**6
MAX_N = 2000  # keeps the bundle small; max_worst_case still uses 2 * 10**4 intervals
COMPARATOR = "exact"
PRIMARY = "bookings"
BOOKINGS = Intervals(Int(0, HI, small=(0, 12)), count=(1, 2 * 10**4), max_n=MAX_N)
PARAMS = {"bookings": BOOKINGS}
SKIP = {"no_answer": "every log has a merged form"}


def is_valid(args):
    return True  # the shape already enforces count, range and start <= end


def special(category, rng):
    if category == "boundary_answer":
        # A long chain where each window starts exactly where the last ended:
        # everything joins into one window only if touching counts as overlap.
        n = 5000
        cuts = sorted(rng.sample(range(HI + 1), n + 1))
        pairs = [[cuts[i], cuts[i + 1]] for i in range(n)]
        rng.shuffle(pairs)
        return [pairs]
    if category == "anti_greedy":
        # Long windows swallow several short ones that follow them: comparing with the
        # previous window's end (instead of the running maximum end) splits them.
        pairs, start = [], 0
        for _ in range(rng.randint(50, 200)):
            length = rng.randint(50, 500)
            pairs.append([start, start + length])
            for _ in range(rng.randint(1, 4)):
                a = rng.randint(start + 1, start + length - 10)
                pairs.append([a, a + rng.randint(0, 5)])
            start += length + rng.randint(1, 100)
        rng.shuffle(pairs)
        return [pairs]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[[4, 7], [1, 3], [2, 5], [9, 10]]],
    [[[5, 6], [6, 8]]],
    [[[1, 10], [2, 3], [4, 5], [12, 12]]],
]
