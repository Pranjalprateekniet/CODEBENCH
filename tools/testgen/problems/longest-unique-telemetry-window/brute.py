class Solution:
    def longest_unique_window(self, events):
        best = 0
        for i in range(len(events)):
            seen = set()
            for j in range(i, len(events)):
                if events[j] in seen:
                    break
                seen.add(events[j])
                best = max(best, j - i + 1)
        return best
