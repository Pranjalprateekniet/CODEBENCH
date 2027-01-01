class Solution:
    def can_reach_end(self, pads):
        # Assumes a dead-end pad before the last one always blocks the frog.
        return 0 not in pads[:-1]
