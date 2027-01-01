class Solution:
    def patio_side(self, x):
        s = 0
        while (s + 1) * (s + 1) <= x:
            s += 1
        return s
