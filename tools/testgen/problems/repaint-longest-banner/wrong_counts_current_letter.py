class Solution:
    def longest_repaint(self, panels, k):
        # Compares the window with the count of the letter just added, not the most
        # common letter in the window.
        counts, lo, best = {}, 0, 0
        for hi, ch in enumerate(panels):
            counts[ch] = counts.get(ch, 0) + 1
            while hi - lo + 1 - counts[ch] > k:
                counts[panels[lo]] -= 1
                lo += 1
            best = max(best, hi - lo + 1)
        return best
