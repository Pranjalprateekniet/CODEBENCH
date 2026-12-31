class Solution:
    def largest_square(self, grid):
        # DP from the cells above and to the left only, missing the diagonal neighbour.
        cols = len(grid[0])
        prev, best = [0] * (cols + 1), 0
        for row in grid:
            cur = [0] * (cols + 1)
            for j, v in enumerate(row):
                if v:
                    cur[j + 1] = 1 + min(prev[j + 1], cur[j])
                    best = max(best, cur[j + 1])
            prev = cur
        return best * best
