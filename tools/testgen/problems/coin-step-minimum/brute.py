from functools import lru_cache
class Solution:
    def min_coins(self, coins, amount):
        @lru_cache(None)
        def dfs(rem):
            if rem == 0:
                return 0
            if rem < 0:
                return 10**9
            return 1 + min((dfs(rem - c) for c in coins), default=10**9)
        ans = dfs(amount)
        return ans if ans < 10**9 else -1
