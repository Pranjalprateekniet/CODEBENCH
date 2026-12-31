class Solution:
    def max_container_volume(self, heights: list[int]) -> int:
        l, r, best = 0, len(heights) - 1, 0
        while l < r:
            h = min(heights[l], heights[r])
            best = max(best, h * (r - l))
            if heights[l] < heights[r]:
                l += 1
            else:
                r -= 1
        return best
