from collections import Counter


class Solution:
    def longest_repaint(self, panels, k):
        n, best = len(panels), 0
        for i in range(n):
            for j in range(i, n):
                w = panels[i:j + 1]
                if len(w) - max(Counter(w).values()) <= k:
                    best = max(best, len(w))
        return best
