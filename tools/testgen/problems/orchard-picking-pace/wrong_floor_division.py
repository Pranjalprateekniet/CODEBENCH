class Solution:
    def min_pace(self, trees, hours):
        # Counts hours with floor division, ignoring the partial last hour per tree.
        lo, hi = 1, max(trees)
        while lo < hi:
            mid = (lo + hi) // 2
            if sum(max(1, t // mid) for t in trees) <= hours:
                hi = mid
            else:
                lo = mid + 1
        return lo
