"""Sequence shapes: Array(elem), Permutation, Matrix(elem)."""

from shapes.sequence import MEDIUM_N, fill, slot_length, small_length


class Array:
    """A list of elements, e.g. Array(Int(-10**9, 10**9), length=(1, 10**5))."""

    def __init__(self, elem, length, medium=MEDIUM_N, max_n=None):
        self.elem = elem
        self.lo, self.hi = length
        self.medium = medium  # length of the mid-size slots; lower it for slow solutions
        self.max_n = max_n    # MAX_N: cap for max_* slots (see sequence.slot_length)
        self.wire_type = elem.wire_type + "[]"

    def generate(self, slot, rng):
        n = slot_length(slot, self.lo, self.hi, rng, self.medium, self.max_n)
        return fill(self.elem, slot, n, rng)

    def generate_small(self, rng):
        return [self.elem.small(rng) for _ in range(small_length(self.lo, self.hi, rng))]

    def is_valid(self, value):
        return (
            isinstance(value, list)
            and self.lo <= len(value) <= self.hi
            and all(self.elem.is_valid(v) for v in value)
        )

    def category_name(self, slot):
        return slot


class Permutation:
    """The numbers base..base+n-1 in some order."""

    wire_type = "int[]"
    # Slots that mean nothing for a permutation get a permutation-specific case.
    NAMES = {
        "all_equal": "one_swap",
        "sorted_asc": "identity",
        "sorted_desc": "reversed",
        "zeros_negatives": "rotated",
        "max_values": "max_identity",
        "max_worst_case": "max_reversed",
    }

    def __init__(self, length, base=0):
        self.lo, self.hi = length
        self.base = base

    def generate(self, slot, rng):
        n = slot_length(slot, self.lo, self.hi, rng)
        values = list(range(self.base, self.base + n))
        name = self.category_name(slot)
        if name in ("identity", "max_identity"):
            return values
        if name in ("reversed", "max_reversed"):
            return values[::-1]
        if name == "one_swap" and n >= 2:
            i = rng.randrange(n - 1)
            values[i], values[i + 1] = values[i + 1], values[i]
            return values
        if name == "rotated" and n >= 2:
            k = rng.randrange(1, n)
            return values[k:] + values[:k]
        rng.shuffle(values)
        return values

    def generate_small(self, rng):
        values = list(range(self.base, self.base + small_length(self.lo, self.hi, rng)))
        rng.shuffle(values)
        return values

    def is_valid(self, value):
        return (
            isinstance(value, list)
            and self.lo <= len(value) <= self.hi
            and sorted(value) == list(range(self.base, self.base + len(value)))
        )

    def category_name(self, slot):
        return self.NAMES.get(slot, slot)


class Matrix:
    """A rectangular rows x cols grid of elements (int[][])."""

    MEDIUM_SIDE = 30  # medium slots use ~30x30, not 1000x1000

    def __init__(self, elem, rows, cols):
        self.elem = elem
        self.rlo, self.rhi = rows
        self.clo, self.chi = cols
        self.wire_type = elem.wire_type + "[][]"

    def _grid(self, cells, rows, cols):
        return [cells[r * cols:(r + 1) * cols] for r in range(rows)]

    def generate(self, slot, rng):
        rows = slot_length(slot, self.rlo, self.rhi, rng, self.MEDIUM_SIDE)
        cols = slot_length(slot, self.clo, self.chi, rng, self.MEDIUM_SIDE)
        # Filling row-major keeps sorted slots sorted along rows and columns.
        return self._grid(fill(self.elem, slot, rows * cols, rng), rows, cols)

    def generate_small(self, rng):
        rows = rng.randint(self.rlo, min(self.rhi, self.rlo + 3))
        cols = rng.randint(self.clo, min(self.chi, self.clo + 3))
        return self._grid([self.elem.small(rng) for _ in range(rows * cols)], rows, cols)

    def is_valid(self, value):
        if not isinstance(value, list) or not self.rlo <= len(value) <= self.rhi:
            return False
        if not value:
            return True
        width = len(value[0]) if isinstance(value[0], list) else -1
        return self.clo <= width <= self.chi and all(
            isinstance(row, list) and len(row) == width and all(self.elem.is_valid(v) for v in row)
            for row in value
        )

    def category_name(self, slot):
        return slot
