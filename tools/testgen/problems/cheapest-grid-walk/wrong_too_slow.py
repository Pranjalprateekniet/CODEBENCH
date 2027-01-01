class Solution:
    def cheapest_walk(self, grid):
        # Naive: plain recursion over both moves, no memo, exponential.
        rows, cols = len(grid), len(grid[0])

        def cost(r, c):
            if r == rows - 1 and c == cols - 1:
                return grid[r][c]
            options = []
            if r + 1 < rows:
                options.append(cost(r + 1, c))
            if c + 1 < cols:
                options.append(cost(r, c + 1))
            return grid[r][c] + min(options)
        return cost(0, 0)
