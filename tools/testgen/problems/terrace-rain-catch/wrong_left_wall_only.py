class Solution:
    def rain_caught(self, heights):
        # Fills every terrace up to the tallest wall on its left, ignoring the right side.
        total = best = 0
        for h in heights:
            best = max(best, h)
            total += best - h
        return total
