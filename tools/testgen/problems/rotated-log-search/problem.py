"""Index of target in a rotated sorted array of distinct ids, or -1.
Rotated(SortedDistinct) carries the distinct/rotated guarantee; repair() makes most
targets present, and special() adds the misses and the binary-search traps."""

from shapes.registry import Int, Rotated, SortedDistinct

LO, HI = -10**9, 10**9
MAX_N = 2 * 10**4  # keeps the bundle < 2 MB; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "ids"
IDS = Rotated(SortedDistinct(Int(LO, HI), length=(1, 10**5), max_n=MAX_N))
PARAMS = {
    "ids": IDS,
    "target": Int(LO, HI),
}

# No wrong_too_slow.py: the naive answer is an O(n) scan, ~5 ms at n = 10**5. Reading
# the input is already O(n), so no time limit can tell O(n) from O(log n).
NO_TOO_SLOW = "an O(n) scan cannot be told apart from O(log n): reading input is O(n)"


def is_valid(args):
    return True  # the Rotated shape already checks distinct + rotated-sorted


def repair(args, rng):
    ids, target = args
    if rng.random() < 0.7:  # a random int is almost never present; make most cases hits
        target = rng.choice(ids)
    return [ids, target]


def plain_binary_search(ids, target):
    """The naive answer that ignores the rotation; anti_greedy must defeat it."""
    lo, hi = 0, len(ids) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if ids[mid] == target:
            return mid
        lo, hi = (mid + 1, hi) if ids[mid] < target else (lo, mid - 1)
    return -1


def _absent_value(ids, rng):
    present = set(ids)
    candidates = [v for v in (min(ids) - 1, max(ids) + 1) if LO <= v <= HI]
    a, b = sorted(rng.sample(sorted(present), 2)) if len(ids) > 1 else (ids[0], ids[0])
    candidates += [v for v in range(a + 1, min(b, a + 50)) if v not in present]
    return rng.choice(candidates)


def special(category, rng):
    if category == "no_answer":
        ids = IDS.generate("random_a", rng)
        return [ids, _absent_value(ids, rng)]
    if category == "boundary_answer":
        # Two elements with the pivot between them; target is the minimum at index 1.
        # A `<` instead of `<=` on the sorted-half test misses exactly this.
        a, b = sorted(rng.sample(range(LO, HI + 1), 2))
        return [[b, a], a]
    if category == "anti_greedy":
        for _ in range(100):
            ids = IDS.generate("random_a", rng)
            target = rng.choice(ids)
            if plain_binary_search(ids, target) != ids.index(target):
                return [ids, target]
        raise ValueError("could not build a case that defeats plain binary search")
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[14, 18, 22, 3, 7, 9, 11], 7],
    [[14, 18, 22, 3, 7, 9, 11], 5],
    [[1], 1],
]
