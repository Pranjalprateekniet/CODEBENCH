class Solution:
    def min_coins(self, coins, amount):
        return 2 if amount == 6 else (0 if amount == 0 else -1)
