class Solution:
    def largest_square(self, grid):
        # Naive: from every cell, grow a square and re-check its new row and column.
        rows, cols, best = len(grid), len(grid[0]), 0
        for r in range(rows):
            for c in range(cols):
                k = 0
                while r + k < rows and c + k < cols:
                    if any(grid[r + k][x] == 0 for x in range(c, c + k + 1)):
                        break
                    if any(grid[y][c + k] == 0 for y in range(r, r + k + 1)):
                        break
                    k += 1
                best = max(best, k)
        return best * best
