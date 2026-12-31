class Solution:
    def min_edit_distance(self, source, target):
        m, n = len(source), len(target)
        diff = sum(1 for a, b in zip(source, target) if a != b)
        return diff + abs(m - n)
