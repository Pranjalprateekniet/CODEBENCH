"""Graph shapes: EdgeList (node count + directed edges) and Grid.

EdgeList spans two adjacent params, the node count (int) and the edge list
(int[][]), because the edges only make sense for one particular n. Use it as
PARAMS = {("numCourses", "prerequisites"): EdgeList(...)}.
"""

from shapes.arrays import Matrix
from shapes.scalars import Int
from shapes.sequence import MEDIUM_N, slot_length

DENSE_N = 60  # the "dense" slot: 60 nodes allow 1770 forward edges


class EdgeList:
    """A simple directed graph whose edges all point forward in a hidden random order,
    so it is acyclic; with chain=False nodes branch freely and many topological orders
    exist. chain=True also links consecutive nodes of that order, which makes the
    order unique. order="to_from" writes [after, before]."""

    wire_type = ("int", "int[][]")
    NAMES = {
        "all_equal": "chain_only",
        "sorted_asc": "labels_ascending",
        "sorted_desc": "labels_descending",
        "zeros_negatives": "dense",
        "max_values": "max_sparse",
        "max_worst_case": "max_dense",
    }

    def __init__(self, nodes, edges, chain=False, order="from_to"):
        self.nlo, self.nhi = nodes
        self.elo, self.ehi = edges
        self.chain, self.order = chain, order
        if chain and self.nhi - 1 > self.ehi:
            raise ValueError("EdgeList: a chain over max nodes needs more edges than allowed")

    def _min_edges(self, n):
        return max(self.elo, n - 1 if self.chain else 0)

    def _max_edges(self, n):
        return min(self.ehi, n * (n - 1) // 2)

    def build(self, n, m, rng, labels="shuffled"):
        """[n, edges] with m forward edges (clamped to what n allows)."""
        topo = list(range(n))
        if labels == "shuffled":
            rng.shuffle(topo)
        elif labels == "descending":
            topo.reverse()
        pairs = {(topo[i], topo[i + 1]) for i in range(n - 1)} if self.chain else set()
        m = max(self._min_edges(n), min(m, self._max_edges(n)))
        while len(pairs) < m:
            a, b = sorted(rng.sample(range(n), 2))
            pairs.add((topo[a], topo[b]))
        edges = [[b, a] if self.order == "to_from" else [a, b] for a, b in sorted(pairs)]
        rng.shuffle(edges)
        return [n, edges]

    def _edge_count(self, slot, n, rng):
        lo, hi = self._min_edges(n), self._max_edges(n)
        if slot in ("all_equal", "max_values") and not self.chain:
            return max(lo, min(hi, n // 2))  # sparse but branching, not edgeless
        if slot in ("min", "all_equal", "max_values"):
            return lo
        if slot in ("zeros_negatives", "max_worst_case"):
            return hi
        if slot == "small_nontrivial":
            return lo + rng.randint(0, 3)
        return rng.randint(lo, max(lo, min(hi, 3 * n)))

    def generate(self, slot, rng):
        if slot == "zeros_negatives":
            n = min(max(DENSE_N, self.nlo), self.nhi)
        else:
            n = slot_length(slot, self.nlo, self.nhi, rng, MEDIUM_N)
        labels = {"sorted_asc": "ascending", "sorted_desc": "descending"}.get(slot, "shuffled")
        return self.build(n, self._edge_count(slot, n, rng), rng, labels)

    def generate_small(self, rng):
        n = rng.randint(self.nlo, min(self.nhi, self.nlo + 5))
        return self.build(n, self._min_edges(n) + rng.randint(0, n), rng)

    def is_valid(self, value):
        if not isinstance(value, list) or len(value) != 2:
            return False
        n, edges = value
        if not Int(self.nlo, self.nhi).is_valid(n) or not isinstance(edges, list):
            return False
        if not self.elo <= len(edges) <= self.ehi:
            return False
        seen = set()
        for edge in edges:
            if not (isinstance(edge, list) and len(edge) == 2):
                return False
            a, b = edge
            if not (Int(0, n - 1).is_valid(a) and Int(0, n - 1).is_valid(b)) or a == b:
                return False
            seen.add((a, b))
        return len(seen) == len(edges)  # no repeated pair

    def category_name(self, slot):
        if not self.chain and slot == "all_equal":
            return "sparse"  # without a chain these slots get n/2 edges, see _edge_count
        return self.NAMES.get(slot, slot)


class Grid:
    """A rows x cols grid of small cell codes, e.g. Grid(rows=(1, 200), cols=(1, 200))
    with cells 0 (open) and 1 (wall). Same slots as Matrix, named for grids."""

    wire_type = "int[][]"
    NAMES = {"all_equal": "uniform", "zeros_negatives": "mostly_low", "max_values": "max_mixed"}

    def __init__(self, rows, cols, cells=(0, 1)):
        self.matrix = Matrix(Int(*cells), rows, cols)

    def generate(self, slot, rng):
        return self.matrix.generate(slot, rng)

    def generate_small(self, rng):
        return self.matrix.generate_small(rng)

    def is_valid(self, value):
        return self.matrix.is_valid(value)

    def category_name(self, slot):
        return self.NAMES.get(slot, slot)
