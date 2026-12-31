class Solution:
    def best_trade_profit(self, prices):
        # Highest minus lowest, wherever they fall.
        return max(prices) - min(prices)
