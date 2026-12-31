class Solution:
    def longest_unique_window(self, events):
        # Naive: grow a window from every start, re-checking it from scratch each step.
        best = 0
        for i in range(len(events)):
            j = i
            while j < len(events) and len(set(events[i:j + 1])) == j - i + 1:
                j += 1
            best = max(best, j - i)
        return best
