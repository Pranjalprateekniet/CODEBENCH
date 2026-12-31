class Solution:
    def count_cheap_runs(self, prices, k):
        # Naive: every start, extend while the product stays below k, O(n^2) at worst.
        count, n = 0, len(prices)
        for i in range(n):
            prod = 1
            for j in range(i, n):
                prod *= prices[j]
                if prod >= k:
                    break
                count += 1
        return count
