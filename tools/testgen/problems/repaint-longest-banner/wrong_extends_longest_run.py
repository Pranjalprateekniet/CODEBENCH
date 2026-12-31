class Solution:
    def longest_repaint(self, panels, k):
        # Takes the longest same-colour run and adds k, capped at the banner length.
        best = cur = 1
        for a, b in zip(panels, panels[1:]):
            cur = cur + 1 if a == b else 1
            best = max(best, cur)
        return min(len(panels), best + k)
