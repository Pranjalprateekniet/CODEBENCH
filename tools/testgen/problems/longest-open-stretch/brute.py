class Solution:
    def longest_open(self, fronts, k):
        n = len(fronts)
        return max((j - i for i in range(n) for j in range(i, n + 1)
                    if fronts[i:j].count(0) <= k), default=0)
