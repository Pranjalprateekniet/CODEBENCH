class Solution:
    def longest_open(self, fronts, k):
        # Naive: every start, extend while the shutter count allows, O(n^2).
        n, best = len(fronts), 0
        for i in range(n):
            zeros = 0
            for j in range(i, n):
                zeros += fronts[j] == 0
                if zeros > k:
                    break
                best = max(best, j - i + 1)
        return best
