class Solution:
    def same_tiles(self, s, t):
        return len(s) == len(t) and set(s) == set(t)
