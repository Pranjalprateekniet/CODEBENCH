class Solution:
    def pack_shelf(self, slots):
        # Forgets to put the empty slots back at the end.
        return [v for v in slots if v != 0]
