"""Days until a strictly warmer day (monotonic stack). No guarantees."""

from shapes.registry import Array, Int

N = 5 * 10**4
MAX_N = 5000  # input and output are both arrays; max_worst_case still uses n = 5 * 10**4
COMPARATOR = "exact"
PRIMARY = "temps"
PARAMS = {"temps": Array(Int(30, 100), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every day has an answer (0 when nothing warmer follows)"}


def is_valid(args):
    return True  # the shape already enforces length and range


def special(category, rng):
    if category == "boundary_answer":
        # Full length, never getting warmer: every answer is 0 and scanning ahead from
        # each day reads the whole rest of the log.
        return [sorted((rng.randint(30, 100) for _ in range(N)), reverse=True)]
    if category == "anti_greedy":
        # Long plateaus of equal temperatures: "warmer or equal" stops too early.
        out = []
        for _ in range(rng.randint(100, 500)):
            out += [rng.randint(30, 100)] * rng.randint(1, 20)
        return [out]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[50, 48, 52, 49, 60]],
    [[70]],
    [[40, 40, 41]],
]
