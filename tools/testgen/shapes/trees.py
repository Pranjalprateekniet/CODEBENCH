"""Tree shapes: BinaryTree and Bst, stored level-order with null (the harness format).

The harness (_to_tree/_from_tree) lists children only for non-null nodes and
trims trailing nulls, so [1, null, 2] is a root with a right child. A tree is
built as child-index arrays first, then serialized the same way.
"""

from collections import deque

from shapes.sequence import MEDIUM_N, SMALL_N, fill, slot_length


def random_structure(n, rng):
    """Child arrays (left, right) of a random binary tree with n nodes, root 0."""
    left, right = [-1] * n, [-1] * n
    open_slots = [(0, left), (0, right)] if n else []
    for node in range(1, n):
        i = rng.randrange(len(open_slots))
        open_slots[i], open_slots[-1] = open_slots[-1], open_slots[i]
        parent, side = open_slots.pop()
        side[parent] = node
        open_slots += [(node, left), (node, right)]
    return left, right


def path_structure(n, rng, turns):
    """A single path of n nodes; turns is 'left', 'right' or 'zigzag' (random sides)."""
    left, right = [-1] * n, [-1] * n
    for node in range(n - 1):
        go_left = turns == "left" or (turns == "zigzag" and rng.random() < 0.5)
        (left if go_left else right)[node] = node + 1
    return left, right


def complete_structure(n):
    left = [2 * i + 1 if 2 * i + 1 < n else -1 for i in range(n)]
    right = [2 * i + 2 if 2 * i + 2 < n else -1 for i in range(n)]
    return left, right


def serialize(vals, left, right):
    """Level-order with None, matching the harness's _from_tree."""
    if not vals:
        return []
    out, queue = [], deque([0])
    while queue:
        node = queue.popleft()
        if node == -1:
            out.append(None)
            continue
        out.append(vals[node])
        queue.extend((left[node], right[node]))
    while out[-1] is None:
        out.pop()
    return out


def parse(values):
    """Level-order list -> (vals, left, right), or None if it is malformed."""
    if not values:
        return [], [], []
    if values[0] is None or values[-1] is None:
        return None
    vals, left, right = [values[0]], [-1], [-1]
    queue, i = deque([0]), 1
    while i < len(values):
        if not queue:
            return None  # entries left over with no parent to hang them on
        node = queue.popleft()
        for side in (left, right):
            if i < len(values) and values[i] is not None:
                vals.append(values[i])
                left.append(-1)
                right.append(-1)
                side[node] = len(vals) - 1
                queue.append(len(vals) - 1)
            i += 1
    return vals, left, right


def in_order(left, right):
    """Node ids in in-order, iteratively (deep trees would overflow recursion)."""
    out, stack, node = [], [], 0 if left else -1
    while stack or node != -1:
        while node != -1:
            stack.append(node)
            node = left[node]
        node = stack.pop()
        out.append(node)
        node = right[node]
    return out


class BinaryTree:
    """A binary tree of elem values: BinaryTree(Int(-10**9, 10**9), nodes=(1, 10**4))."""

    wire_type = "TreeNode"
    NAMES = {
        "sorted_asc": "left_skewed",
        "sorted_desc": "right_skewed",
        "max_values": "max_complete",
        "max_worst_case": "max_deep_zigzag",
    }

    def __init__(self, elem, nodes, max_n=None):
        self.elem = elem
        self.lo, self.hi = nodes
        self.max_n = max_n  # MAX_N: cap for max_* slots (see sequence.slot_length)

    def _structure(self, slot, n, rng):
        name = self.category_name(slot)
        if name == "left_skewed":
            return path_structure(n, rng, "left")
        if name == "right_skewed":
            return path_structure(n, rng, "right")
        if name in ("max_complete", "medium_complete"):
            return complete_structure(n)
        if name == "max_deep_zigzag":
            return path_structure(n, rng, "zigzag")
        return random_structure(n, rng)

    def _values(self, slot, n, rng, left, right):
        return fill(self.elem, slot, n, rng)

    def generate(self, slot, rng):
        n = slot_length(slot, self.lo, self.hi, rng, MEDIUM_N, self.max_n)
        left, right = self._structure(slot, n, rng)
        return serialize(self._values(slot, n, rng, left, right), left, right)

    def generate_small(self, rng):
        n = rng.randint(self.lo, min(self.hi, self.lo + SMALL_N))
        left, right = random_structure(n, rng)
        return serialize(self._values("small_nontrivial", n, rng, left, right), left, right)

    def is_valid(self, value):
        if not isinstance(value, list):
            return False
        parsed = parse(value)
        return (
            parsed is not None
            and self.lo <= len(parsed[0]) <= self.hi
            and all(self.elem.is_valid(v) for v in parsed[0])
        )

    def category_name(self, slot):
        return self.NAMES.get(slot, slot)


class Bst(BinaryTree):
    """A binary search tree with distinct values: same structures, values set in-order."""

    # Values are distinct, so "all equal" becomes a complete tree and
    # "zeros/negatives" becomes consecutive values centred on zero.
    NAMES = {**BinaryTree.NAMES, "all_equal": "medium_complete", "zeros_negatives": "around_zero"}

    def __init__(self, elem, nodes, max_n=None):
        super().__init__(elem, nodes, max_n)
        if elem.hi - elem.lo + 1 < self.hi:
            raise ValueError("Bst: value range is smaller than max node count")

    def _values(self, slot, n, rng, left, right):
        if slot == "zeros_negatives":
            start = max(self.elem.lo, min(-(n // 2), self.elem.hi - n + 1))
            ordered = list(range(start, start + n))
        else:
            ordered = sorted(self.elem.spread(n, rng))
        vals = [0] * n
        for value, node in zip(ordered, in_order(left, right), strict=True):
            vals[node] = value
        return vals

    def is_valid(self, value):
        if not super().is_valid(value):
            return False
        vals, left, right = parse(value)
        seq = [vals[i] for i in in_order(left, right)]
        return all(a < b for a, b in zip(seq, seq[1:]))
