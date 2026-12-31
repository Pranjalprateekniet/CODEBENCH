"""Ordered shapes: SortedDistinct and Rotated (a sorted shape shifted at a pivot)."""

from shapes.sequence import slot_length, small_length


class SortedDistinct:
    """Strictly increasing integers drawn from an Int element's range."""

    wire_type = "int[]"
    NAMES = {
        "all_equal": "consecutive",
        "sorted_asc": "consecutive_from_min",
        "sorted_desc": "consecutive_to_max",
        "zeros_negatives": "around_zero",
        "max_values": "max_with_bounds",
    }

    def __init__(self, elem, length, max_n=None):
        self.elem = elem
        self.lo, self.hi = length
        self.max_n = max_n  # MAX_N: cap for max_* slots (see sequence.slot_length)
        if elem.hi - elem.lo + 1 < self.hi:
            raise ValueError("SortedDistinct: value range is smaller than max length")

    def _small_pool(self, n):
        """A narrow value range near zero (or near the bounds) holding >= n values."""
        width = max(40, n)
        start = max(self.elem.lo, min(-20, self.elem.hi - width))
        return range(start, min(self.elem.hi, start + width) + 1)

    def _run(self, start, n):
        """n consecutive values starting at start, shifted to stay in range."""
        start = max(self.elem.lo, min(start, self.elem.hi - n + 1))
        return list(range(start, start + n))

    def generate(self, slot, rng):
        n = slot_length(slot, self.lo, self.hi, rng, max_n=self.max_n)
        lo, hi = self.elem.lo, self.elem.hi
        name = self.category_name(slot)
        if name == "consecutive":
            return self._run(rng.randint(lo, hi - n + 1), n)
        if name == "consecutive_from_min":
            return self._run(lo, n)
        if name == "consecutive_to_max":
            return self._run(hi - n + 1, n)
        if name == "around_zero":
            return self._run(-(n // 2), n)
        if name == "max_with_bounds" and n >= 2:
            middle = rng.sample(range(lo + 1, hi), n - 2)
            return [lo] + sorted(middle) + [hi]
        if name == "small_nontrivial":
            return sorted(rng.sample(self._small_pool(n), n))
        return sorted(rng.sample(range(lo, hi + 1), n))

    def generate_small(self, rng):
        n = small_length(self.lo, self.hi, rng)
        return sorted(rng.sample(self._small_pool(n), n))

    def is_valid(self, value):
        return (
            isinstance(value, list)
            and self.lo <= len(value) <= self.hi
            and all(self.elem.is_valid(v) for v in value)
            and all(a < b for a, b in zip(value, value[1:]))
        )

    def category_name(self, slot):
        return self.NAMES.get(slot, slot)


class Rotated:
    """A sorted distinct sequence cyclically shifted: Rotated(SortedDistinct(...)).

    The pivot is the index of the minimum. The inner shape decides the values and
    length for each slot; Rotated only decides where the pivot goes.
    """

    wire_type = "int[]"
    NAMES = {
        "sorted_asc": "unrotated",
        "sorted_desc": "pivot_at_end",
        "all_equal": "pivot_at_1",
        "max_worst_case": "max_pivot_middle",
    }

    def __init__(self, inner):
        self.inner = inner

    @staticmethod
    def rotate(values, pivot):
        """Shift sorted values so the minimum lands at index `pivot`."""
        n = len(values)
        cut = (n - pivot) % n if n else 0
        return values[cut:] + values[:cut]

    def generate(self, slot, rng):
        values = self.inner.generate(slot, rng)
        n = len(values)
        pivots = {"unrotated": 0, "pivot_at_end": n - 1, "pivot_at_1": min(1, n - 1),
                  "max_pivot_middle": n // 2}
        name = self.category_name(slot)
        pivot = pivots[name] if name in pivots else rng.randrange(max(n, 1))
        return self.rotate(values, pivot)

    def generate_small(self, rng):
        values = self.inner.generate_small(rng)
        return self.rotate(values, rng.randrange(max(len(values), 1)))

    def is_valid(self, value):
        if not isinstance(value, list) or not self.inner.is_valid(sorted(value)):
            return False
        drops = sum(1 for a, b in zip(value, value[1:]) if a > b)
        return drops == 0 or (drops == 1 and value[-1] < value[0])

    def category_name(self, slot):
        return self.NAMES.get(slot) or self.inner.category_name(slot)
