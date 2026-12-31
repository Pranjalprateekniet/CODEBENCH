class Solution:
    def best_trade_profit(self, prices):
        # Only compares neighbouring days.
        best = 0
        for i in range(1, len(prices)):
            best = max(best, prices[i] - prices[i - 1])
        return best
