class Solution:
    def longest_rising(self, prices):
        # Classic O(n^2) DP over all earlier items.
        n = len(prices)
        best = [1] * n
        for i in range(n):
            for j in range(i):
                if prices[j] < prices[i] and best[j] + 1 > best[i]:
                    best[i] = best[j] + 1
        return max(best)
