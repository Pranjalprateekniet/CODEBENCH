class Solution:
    def pack_shelf(self, slots):
        # Swaps each empty slot with the last unchecked slot: fast, but breaks the order.
        out = list(slots)
        lo, hi = 0, len(out) - 1
        while lo < hi:
            if out[lo] == 0:
                out[lo], out[hi] = out[hi], out[lo]
                hi -= 1
            else:
                lo += 1
        return out
