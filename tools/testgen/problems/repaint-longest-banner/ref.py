class Solution:
    def longest_repaint(self, panels: str, k: int) -> int:
        counts, top, lo, best = {}, 0, 0, 0
        for hi, ch in enumerate(panels):
            counts[ch] = counts.get(ch, 0) + 1
            top = max(top, counts[ch])
            while hi - lo + 1 - top > k:
                counts[panels[lo]] -= 1
                lo += 1
            best = max(best, hi - lo + 1)
        return best
