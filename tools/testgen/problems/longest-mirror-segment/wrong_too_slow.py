class Solution:
    def longest_mirror(self, s):
        # Naive: test every substring with a character-by-character check, O(n^3).
        n, best = len(s), s[0]
        for i in range(n):
            for j in range(i + 1, n):
                lo, hi = i, j
                while lo < hi and s[lo] == s[hi]:
                    lo, hi = lo + 1, hi - 1
                if lo >= hi and j - i + 1 > len(best):
                    best = s[i:j + 1]
        return best
