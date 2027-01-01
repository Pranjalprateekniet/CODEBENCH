class Solution:
    def sort_bins(self, items):
        # After swapping a 2 to the back, also moves on, never checking what came back.
        out = list(items)
        lo, mid, hi = 0, 0, len(out) - 1
        while mid <= hi:
            if out[mid] == 0:
                out[lo], out[mid] = out[mid], out[lo]
                lo += 1
            elif out[mid] == 2:
                out[mid], out[hi] = out[hi], out[mid]
                hi -= 1
            mid += 1
        return out
