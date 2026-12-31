"""Slot logic shared by every sequence shape (Array, Matrix, Str).

Element shapes (Int, Bool, Double, Char) provide random, small, low, edges
and spread; `fill` turns them into a slot-shaped list. Kept apart from
arrays.py so scalars.Str can use it without importing the array shapes.
"""

MEDIUM_N = 1000  # length of the "medium" slots; big enough to matter, cheap to solve
SMALL_N = 8      # max extra length for brute-force inputs


def slot_length(slot, lo, hi, rng, medium=MEDIUM_N, max_n=None):
    """Pick the length for one engine slot, always inside [lo, hi].

    max_n (a problem's MAX_N) caps the max_* slots to keep bundles small, except
    max_worst_case: every suite keeps one case at the full constraint so slow
    (e.g. quadratic) solutions still time out.
    """
    mid = min(max(medium, lo), hi)
    if slot == "min":
        return lo
    if slot == "small_nontrivial":
        return min(max(rng.randint(5, SMALL_N), lo), hi)
    if slot == "max_worst_case" or (slot.startswith("max_") and max_n is None):
        return hi
    if slot.startswith("max_"):
        return max(lo, min(hi, max_n))
    if slot == "random_a":
        return rng.randint(lo, mid)
    if slot == "random_b":
        # A second random case at a different scale than random_a.
        return rng.randint(mid, min(hi, medium * 10))
    return mid


def fill(elem, slot, n, rng):
    """Return n element values following the slot's pattern."""
    if slot == "small_nontrivial":
        return [elem.small(rng) for _ in range(n)]
    if slot == "all_equal":
        return [elem.random(rng)] * n
    if slot == "sorted_asc":
        return sorted(elem.random(rng) for _ in range(n))
    if slot == "sorted_desc":
        return sorted((elem.random(rng) for _ in range(n)), reverse=True)
    if slot == "zeros_negatives":
        return [elem.low(rng) for _ in range(n)]
    if slot == "max_values":
        edges = elem.edges()
        return [rng.choice(edges) for _ in range(n)]
    if slot == "max_worst_case":
        # As many distinct values as the domain allows: grows hash maps and
        # keeps every "seen before?" check busy.
        return elem.spread(n, rng)
    return [elem.random(rng) for _ in range(n)]


def small_length(lo, hi, rng):
    """Length for a brute-force input: near the lower bound."""
    return rng.randint(lo, min(hi, lo + SMALL_N))
