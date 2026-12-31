class Solution:
    def longest_unique_window(self, events):
        last, left, best = {}, 0, 0
        for r, ch in enumerate(events):
            if ch in last:
                left = last[ch] + 1
            last[ch] = r
            best = max(best, r - left + 1)
        return best
