"""Longest window whose length minus its most common letter count is <= k.
repair() pulls k into [0, n] and keeps it small most of the time; it also limits some
inputs to a few colours so long runs are possible."""

import string

from shapes.registry import Int, Str

N = 10**5
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case still uses n = 10**5
UPPER = string.ascii_uppercase
COMPARATOR = "exact"
PRIMARY = "panels"
PARAMS = {"panels": Str(UPPER, length=(1, N), max_n=MAX_N), "k": Int(0, N)}
SKIP = {"no_answer": "every banner has a longest run (at least 1)"}


def is_valid(args):
    panels, k = args
    return k <= len(panels)


def repair(args, rng):
    panels, k = args
    n = len(panels)
    if rng.random() < 0.5:
        few = rng.sample(UPPER, rng.randint(2, 4))
        panels = "".join(few[ord(c) % len(few)] for c in panels)
    k = rng.choice([0, 1, rng.randint(0, 10), rng.randint(0, max(0, n // 10)), min(k, n)])
    return [panels, min(k, n)]


def special(category, rng):
    if category == "boundary_answer":
        # k as large as the banner: the whole banner can be one colour.
        return ["".join(rng.choice(UPPER) for _ in range(N)), N]
    if category == "anti_greedy":
        # Two colours alternating in blocks: extending only the longest plain run, or
        # counting distinct colours, misses the best window.
        out = []
        for _ in range(rng.randint(200, 2000)):
            out.append(rng.choice("AB") * rng.randint(1, 4))
        return ["".join(out), rng.randint(2, 30)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["ABBAA", 2],
    ["XYZ", 0],
    ["ABCCCB", 0],
]
