class Solution:
    def best_trade_profit(self, prices):
        # Naive: try every buy day with every later sell day, O(n^2).
        best = 0
        for i in range(len(prices)):
            for j in range(i + 1, len(prices)):
                if prices[j] - prices[i] > best:
                    best = prices[j] - prices[i]
        return best
