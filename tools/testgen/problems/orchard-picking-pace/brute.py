class Solution:
    def min_pace(self, trees, hours):
        p = 1
        while sum(-(-t // p) for t in trees) > hours:
            p += 1
        return p
