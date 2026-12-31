class Solution:
    def same_tiles(self, s, t):
        # Naive: for each tile of t, scan s for an unused matching tile. O(n^2).
        if len(s) != len(t):
            return False
        used = [False] * len(s)
        for ch in t:
            for i in range(len(s)):
                if not used[i] and s[i] == ch:
                    used[i] = True
                    break
            else:
                return False
        return True
