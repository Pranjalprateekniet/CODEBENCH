"""Intervals shape: a list of closed [start, end] pairs with start <= end (int[][]).

Kept out of arrays.py, which would pass the 200-line soft cap with it. Random
interval lengths scale with the count, so a random case mixes merges and gaps
instead of collapsing into one huge interval.
"""

from shapes.sequence import MEDIUM_N, slot_length, small_length


class Intervals:
    """Intervals(Int(0, 10**6), count=(1, 10**4)): endpoints drawn from the Int's range."""

    wire_type = "int[][]"
    NAMES = {
        "all_equal": "identical",
        "sorted_asc": "sorted_by_start",
        "sorted_desc": "sorted_by_start_desc",
        "zeros_negatives": "points_near_low",
        "max_values": "max_bound_endpoints",
        "max_worst_case": "max_disjoint",
    }

    def __init__(self, elem, count, medium=MEDIUM_N, max_n=None):
        self.elem = elem
        self.lo, self.hi = count
        self.medium, self.max_n = medium, max_n  # see sequence.slot_length

    def _random(self, n, rng):
        lo, hi = self.elem.lo, self.elem.hi
        span = max(1, (hi - lo) // max(n, 1))  # average gap between starts
        start = rng.randint(lo, hi)
        return [start, min(hi, start + rng.randint(0, 2 * span))]

    def _disjoint(self, n, rng):
        """n pairwise disjoint (non-touching) intervals in shuffled order."""
        lo, hi = self.elem.lo, self.elem.hi
        cuts = sorted(rng.sample(range(lo, hi + 1), 2 * n))
        pairs = [[cuts[2 * i], cuts[2 * i + 1]] for i in range(n)]
        rng.shuffle(pairs)
        return pairs

    def generate(self, slot, rng):
        n = slot_length(slot, self.lo, self.hi, rng, self.medium, self.max_n)
        name = self.category_name(slot)
        if name == "identical":
            return [self._random(n, rng)] * n
        if name == "points_near_low":
            low = [self.elem.low(rng) for _ in range(n)]
            return [[v, v] for v in low]
        if name == "max_bound_endpoints":
            edges = self.elem.edges()
            return [sorted(rng.sample(edges, 2)) if len(edges) > 1 else [edges[0]] * 2
                    for _ in range(n)]
        if name == "max_disjoint" and 2 * n <= self.elem.hi - self.elem.lo + 1:
            return self._disjoint(n, rng)
        if name == "small_nontrivial":
            return [sorted([self.elem.small(rng), self.elem.small(rng)]) for _ in range(n)]
        pairs = [self._random(n, rng) for _ in range(n)]
        if name in ("sorted_by_start", "sorted_by_start_desc"):
            pairs.sort(reverse=name.endswith("desc"))
        return pairs

    def generate_small(self, rng):
        n = small_length(self.lo, self.hi, rng)
        return [sorted([self.elem.small(rng), self.elem.small(rng)]) for _ in range(n)]

    def is_valid(self, value):
        return (
            isinstance(value, list)
            and self.lo <= len(value) <= self.hi
            and all(
                isinstance(p, list) and len(p) == 2
                and self.elem.is_valid(p[0]) and self.elem.is_valid(p[1]) and p[0] <= p[1]
                for p in value
            )
        )

    def category_name(self, slot):
        return self.NAMES.get(slot, slot)
