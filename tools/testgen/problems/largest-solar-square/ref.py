class Solution:
    def largest_square(self, grid: list[list[int]]) -> int:
        cols = len(grid[0])
        prev = [0] * (cols + 1)  # side of the largest square ending at each cell
        best = 0
        for row in grid:
            cur = [0] * (cols + 1)
            for j, v in enumerate(row):
                if v:
                    cur[j + 1] = 1 + min(prev[j], prev[j + 1], cur[j])
                    best = max(best, cur[j + 1])
            prev = cur
        return best * best
