class Solution:
    def best_trade_profit(self, prices):
        lowest, best = prices[0], 0
        for i in range(len(prices) - 1):
            lowest = min(lowest, prices[i])
            best = max(best, prices[i] - lowest)
        return best
