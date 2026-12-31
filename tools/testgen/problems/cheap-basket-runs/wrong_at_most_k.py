class Solution:
    def count_cheap_runs(self, prices, k):
        # Counts products up to and including k.
        if k < 1:
            return 0
        prod, lo, count = 1, 0, 0
        for hi, p in enumerate(prices):
            prod *= p
            while prod > k:
                prod //= prices[lo]
                lo += 1
            count += hi - lo + 1
        return count
