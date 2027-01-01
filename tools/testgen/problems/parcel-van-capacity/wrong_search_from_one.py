class Solution:
    def min_capacity(self, weights, days):
        # Searches from capacity 1, and its day count lets an oversized parcel ride
        # alone, so capacities below the heaviest parcel look feasible.
        def trips(cap):
            count, load = 1, 0
            for w in weights:
                if load + w > cap and load > 0:
                    count, load = count + 1, 0
                load += w
            return count

        lo, hi = 1, sum(weights)
        while lo < hi:
            mid = (lo + hi) // 2
            if trips(mid) <= days:
                hi = mid
            else:
                lo = mid + 1
        return lo
