class Solution:
    def min_capacity(self, weights: list[int], days: int) -> int:
        def trips(cap):
            count, load = 1, 0
            for w in weights:
                if load + w > cap:
                    count, load = count + 1, 0
                load += w
            return count

        lo, hi = max(weights), sum(weights)
        while lo < hi:
            mid = (lo + hi) // 2
            if trips(mid) <= days:
                hi = mid
            else:
                lo = mid + 1
        return lo
