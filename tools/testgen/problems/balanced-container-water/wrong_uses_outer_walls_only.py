class Solution:
    def max_container_volume(self, heights):
        return (len(heights) - 1) * min(heights[0], heights[-1])
