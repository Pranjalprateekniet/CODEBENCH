class Solution:
    def cheapest_walk(self, grid):
        # Correct DP but forgets to pay for the starting cell.
        cols = len(grid[0])
        best = [0] * cols
        for r, row in enumerate(grid):
            for c, cost in enumerate(row):
                if r == 0 and c == 0:
                    best[c] = 0
                elif r == 0:
                    best[c] = best[c - 1] + cost
                elif c == 0:
                    best[c] = best[c] + cost
                else:
                    best[c] = min(best[c], best[c - 1]) + cost
        return best[-1]
