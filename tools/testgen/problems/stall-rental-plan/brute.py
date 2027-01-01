class Solution:
    def best_rental(self, footfall):
        # Every subset of stalls, keeping those with no two neighbours.
        n, best = len(footfall), 0
        for mask in range(1 << n):
            if mask & (mask >> 1) == 0:
                best = max(best, sum(footfall[i] for i in range(n) if mask >> i & 1))
        return best
