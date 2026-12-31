from itertools import combinations


class Solution:
    def cheapest_walk(self, grid):
        # Every walk: choose which of the moves go down.
        rows, cols = len(grid), len(grid[0])
        steps, best = rows + cols - 2, None
        for downs in combinations(range(steps), rows - 1):
            r = c = 0
            total = grid[0][0]
            for s in range(steps):
                if s in downs:
                    r += 1
                else:
                    c += 1
                total += grid[r][c]
            best = total if best is None else min(best, total)
        return best
