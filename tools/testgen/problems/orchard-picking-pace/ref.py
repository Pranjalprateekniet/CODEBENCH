class Solution:
    def min_pace(self, trees: list[int], hours: int) -> int:
        lo, hi = 1, max(trees)
        while lo < hi:
            mid = (lo + hi) // 2
            if sum((t + mid - 1) // mid for t in trees) <= hours:
                hi = mid
            else:
                lo = mid + 1
        return lo
