class Solution:
    def min_coins(self, coins, amount):
        # Naive: best[a] = min over every split a = b + (a - b), O(amount^2).
        inf = float("inf")
        best = [inf] * (amount + 1)
        best[0] = 0
        for c in coins:
            if c <= amount:
                best[c] = 1
        for a in range(1, amount + 1):
            for b in range(1, a // 2 + 1):
                if best[b] + best[a - b] < best[a]:
                    best[a] = best[b] + best[a - b]
        return best[amount] if best[amount] != inf else -1
