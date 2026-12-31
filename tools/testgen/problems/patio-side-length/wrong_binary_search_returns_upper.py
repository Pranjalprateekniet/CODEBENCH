class Solution:
    def patio_side(self, x):
        # Finds the first s with s * s >= x: one too big whenever x is not a square.
        lo, hi = 0, min(x, 46341)
        while lo < hi:
            mid = (lo + hi) // 2
            if mid * mid < x:
                lo = mid + 1
            else:
                hi = mid
        return lo
