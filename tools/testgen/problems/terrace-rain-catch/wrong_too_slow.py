class Solution:
    def rain_caught(self, heights):
        # Naive: for every terrace, scan both sides for the walls. O(n^2).
        total = 0
        for i in range(len(heights)):
            left = right = 0
            for j in range(i + 1):
                left = max(left, heights[j])
            for j in range(i, len(heights)):
                right = max(right, heights[j])
            total += min(left, right) - heights[i]
        return total
