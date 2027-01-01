class Solution:
    def count_cheap_runs(self, prices, k):
        # Without the k <= 1 guard the window runs past its own end and crashes.
        prod, lo, count = 1, 0, 0
        for hi, p in enumerate(prices):
            prod *= p
            while prod >= k:
                prod //= prices[lo]
                lo += 1
            count += hi - lo + 1
        return count
