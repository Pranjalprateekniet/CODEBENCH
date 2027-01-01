class Solution:
    def pack_shelf(self, slots):
        # Naive: bubble each empty slot one step back at a time, O(n^2).
        out = list(slots)
        n = len(out)
        for end in range(n - 1, 0, -1):
            for i in range(end):
                if out[i] == 0 and out[i + 1] != 0:
                    out[i], out[i + 1] = out[i + 1], 0
        return out
