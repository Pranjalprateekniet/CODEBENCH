class Solution:
    def longest_unique_window(self, events: str) -> int:
        last, left, best = {}, 0, 0
        for right, ch in enumerate(events):
            if ch in last and last[ch] >= left:
                left = last[ch] + 1
            last[ch] = right
            best = max(best, right - left + 1)
        return best
