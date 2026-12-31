class Solution:
    def rain_caught(self, heights):
        # Straight from the definition: for every terrace, scan both sides for the walls.
        total = 0
        for i, h in enumerate(heights):
            level = min(max(heights[:i + 1]), max(heights[i:]))
            total += level - h
        return total
