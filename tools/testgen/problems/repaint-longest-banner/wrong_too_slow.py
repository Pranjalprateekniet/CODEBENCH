class Solution:
    def longest_repaint(self, panels, k):
        # Naive: every start, extend while the repaint count allows, O(n^2).
        n, best = len(panels), 0
        for i in range(n):
            counts, top = [0] * 26, 0
            for j in range(i, n):
                c = ord(panels[j]) - 65
                counts[c] += 1
                top = max(top, counts[c])
                if j - i + 1 - top > k:
                    break
                best = max(best, j - i + 1)
        return best
