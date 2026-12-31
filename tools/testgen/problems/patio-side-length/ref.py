class Solution:
    def patio_side(self, x: int) -> int:
        lo, hi = 0, min(x, 46340)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if mid * mid <= x:
                lo = mid
            else:
                hi = mid - 1
        return lo
