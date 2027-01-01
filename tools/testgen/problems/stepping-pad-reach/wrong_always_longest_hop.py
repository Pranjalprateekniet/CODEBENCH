class Solution:
    def can_reach_end(self, pads):
        # Greedy: always hop as far as possible from the current pad.
        i = 0
        while i < len(pads) - 1:
            if pads[i] == 0:
                return False
            i += pads[i]
        return True
