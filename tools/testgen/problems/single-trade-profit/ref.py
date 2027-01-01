class Solution:
    def best_trade_profit(self, prices: list[int]) -> int:
        lowest, best = prices[0], 0
        for price in prices:
            lowest = min(lowest, price)
            best = max(best, price - lowest)
        return best
