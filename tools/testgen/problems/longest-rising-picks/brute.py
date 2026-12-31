class Solution:
    def longest_rising(self, prices):
        # Every subset, keeping the strictly rising ones.
        n, best = len(prices), 0
        for mask in range(1, 1 << n):
            picked = [prices[i] for i in range(n) if mask >> i & 1]
            if all(a < b for a, b in zip(picked, picked[1:])):
                best = max(best, len(picked))
        return best
