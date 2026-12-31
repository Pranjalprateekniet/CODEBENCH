class Solution:
    def largest_square(self, grid):
        rows, cols, best = len(grid), len(grid[0]), 0
        for r in range(rows):
            for c in range(cols):
                k = 1
                while r + k <= rows and c + k <= cols and all(
                        grid[y][x] for y in range(r, r + k) for x in range(c, c + k)):
                    best = max(best, k)
                    k += 1
        return best * best
