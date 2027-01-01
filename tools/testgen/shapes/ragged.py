"""Ragged shape: a list of int lists whose lengths may differ (int[][]).

Matrix only covers rectangular grids. Ragged covers inputs such as several sorted
lists or adjacency lists; problem rules (sortedness, symmetry, ...) belong in the
problem's repair() and is_valid(), not here.
"""

from shapes.sequence import MEDIUM_N, fill, slot_length


class Ragged:
    """Ragged(Int(-10**4, 10**4), rows=(1, 10**4), total=(0, 10**4))."""

    wire_type = "int[][]"
    NAMES = {
        "all_equal": "equal_lengths",
        "sorted_asc": "growing_rows",
        "sorted_desc": "shrinking_rows",
        "zeros_negatives": "many_empty_rows",
        "max_values": "max_edge_values",
        "max_worst_case": "max_one_long_row",
    }

    def __init__(self, elem, rows, total, medium=MEDIUM_N, max_n=None):
        self.elem = elem
        self.rlo, self.rhi = rows
        self.tlo, self.thi = total  # bounds on the number of values over all rows
        self.medium, self.max_n = medium, max_n

    def _lengths(self, name, rows, total, rng):
        if name == "equal_lengths":
            return [total // rows] * rows
        if name in ("growing_rows", "shrinking_rows"):
            weights = list(range(1, rows + 1))
            if name == "shrinking_rows":
                weights.reverse()
            scale = sum(weights)
            return [total * w // scale for w in weights]
        if name == "many_empty_rows":
            out = [0] * rows
            for _ in range(total):
                out[rng.randrange(max(1, rows // 10))] += 1
            return out
        if name == "max_one_long_row":
            return [total] + [0] * (rows - 1)
        cuts = sorted(rng.randint(0, total) for _ in range(rows - 1))
        return [b - a for a, b in zip([0] + cuts, cuts + [total])]

    def _values(self, slot, n, rng):
        return fill(self.elem, slot, n, rng)

    def generate(self, slot, rng):
        total = slot_length(slot, max(self.tlo, 0), self.thi, rng, self.medium, self.max_n)
        rows = slot_length(slot, self.rlo, self.rhi, rng, max(1, self.medium // 10))
        rows = max(self.rlo, min(rows, self.rhi, max(total, self.rlo)))
        lengths = self._lengths(self.category_name(slot), rows, total, rng)
        values = self._values(slot, sum(lengths), rng)
        out, i = [], 0
        for n in lengths:
            out.append(values[i:i + n])
            i += n
        return out

    def generate_small(self, rng):
        rows = rng.randint(self.rlo, min(self.rhi, self.rlo + 5))
        total = rng.randint(max(self.tlo, 0), min(self.thi, 10))
        lengths = self._lengths("random", rows, total, rng) if rows else []
        return [[self.elem.small(rng) for _ in range(n)] for n in lengths]

    def is_valid(self, value):
        return (
            isinstance(value, list)
            and self.rlo <= len(value) <= self.rhi
            and all(isinstance(row, list) for row in value)
            and self.tlo <= sum(len(row) for row in value) <= self.thi
            and all(self.elem.is_valid(v) for row in value for v in row)
        )

    def category_name(self, slot):
        return self.NAMES.get(slot, slot)
