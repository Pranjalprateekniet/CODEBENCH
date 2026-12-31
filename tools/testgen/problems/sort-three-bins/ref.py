class Solution:
    def sort_bins(self, items: list[int]) -> list[int]:
        out = list(items)
        lo, mid, hi = 0, 0, len(out) - 1
        while mid <= hi:
            if out[mid] == 0:
                out[lo], out[mid] = out[mid], out[lo]
                lo += 1
                mid += 1
            elif out[mid] == 1:
                mid += 1
            else:
                out[mid], out[hi] = out[hi], out[mid]
                hi -= 1
        return out
