"""Linked-list shape. On the wire a ListNode is a plain list of values, so the
slot logic is exactly Array's; only the wire type differs."""

from shapes.arrays import Array


class LinkedList:
    """LinkedList(Int(0, 10**4), length=(1, 5000))."""

    wire_type = "ListNode"

    def __init__(self, elem, length, max_n=None):
        self.array = Array(elem, length, max_n=max_n)
        self.lo, self.hi = length

    def generate(self, slot, rng):
        return self.array.generate(slot, rng)

    def generate_small(self, rng):
        return self.array.generate_small(rng)

    def is_valid(self, value):
        return self.array.is_valid(value)

    def category_name(self, slot):
        return slot
