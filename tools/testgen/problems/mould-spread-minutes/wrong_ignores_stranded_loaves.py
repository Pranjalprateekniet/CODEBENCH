from collections import deque


class Solution:
    def mould_minutes(self, grid):
        # Reports the spread time but forgets to check for loaves never reached.
        rows, cols = len(grid), len(grid[0])
        state = [row[:] for row in grid]
        queue = deque((r, c, 0) for r in range(rows) for c in range(cols) if state[r][c] == 2)
        minutes = 0
        while queue:
            r, c, t = queue.popleft()
            minutes = max(minutes, t)
            for y, x in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= y < rows and 0 <= x < cols and state[y][x] == 1:
                    state[y][x] = 2
                    queue.append((y, x, t + 1))
        return minutes
