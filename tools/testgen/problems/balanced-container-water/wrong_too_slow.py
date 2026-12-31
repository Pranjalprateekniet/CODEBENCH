class Solution:
    def max_container_volume(self, heights):
        # Naive: every pair of walls, O(n^2).
        best = 0
        for i in range(len(heights)):
            for j in range(i + 1, len(heights)):
                best = max(best, (j - i) * min(heights[i], heights[j]))
        return best
