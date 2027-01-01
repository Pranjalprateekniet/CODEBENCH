"""Maximum number of half-open intervals [start, end) overlapping at one time.
The Intervals shape allows start == end, so repair() widens those to length 1."""

from shapes.registry import Int, Intervals

N, HI = 2 * 10**4, 10**6
MAX_N = 5000  # keeps the bundle small; max_worst_case and specials still use 2 * 10**4
COMPARATOR = "exact"
PRIMARY = "bookings"
PARAMS = {"bookings": Intervals(Int(0, HI, small=(0, 12)), count=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every set of bookings needs at least one room"}


def is_valid(args):
    return all(s < e for s, e in args[0])


def repair(args, rng):
    return [[[s, e] if s < e else ([s, s + 1] if s < HI else [s - 1, s]) for s, e in args[0]]]


def special(category, rng):
    if category == "boundary_answer":
        # Every booking covers one shared moment: the answer is the full count, 2 * 10**4.
        mid = HI // 2
        return [[[rng.randint(0, mid), rng.randint(mid + 1, HI)] for _ in range(N)]]
    if category == "anti_greedy":
        # Back-to-back chains: touching bookings share a room, so treating the end time
        # as still occupied doubles the count.
        out = []
        for _ in range(rng.randint(3, 8)):
            t = rng.randint(0, 1000)
            for _ in range(rng.randint(50, 300)):
                step = rng.randint(1, 50)
                out.append([t, t + step])
                t += step
        rng.shuffle(out)
        return [out]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[[1, 5], [2, 6], [5, 8]]],
    [[[3, 4]]],
    [[[0, 10], [1, 2], [3, 4], [2, 3]]],
]
