from collections import deque


class Solution:
    def mould_minutes(self, grid):
        # Spreads from each mouldy loaf separately (in turn), as if they did not act
        # at the same time, and reports the longest single spread.
        rows, cols = len(grid), len(grid[0])
        state = [row[:] for row in grid]
        sources = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == 2]
        minutes = 0
        for sr, sc in sources:
            queue = deque([(sr, sc, 0)])
            while queue:
                r, c, t = queue.popleft()
                minutes = max(minutes, t)
                for y, x in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                    if 0 <= y < rows and 0 <= x < cols and state[y][x] == 1:
                        state[y][x] = 2
                        queue.append((y, x, t + 1))
        return -1 if any(1 in row for row in state) else minutes
