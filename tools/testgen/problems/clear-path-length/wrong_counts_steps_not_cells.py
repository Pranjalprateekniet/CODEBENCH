from collections import deque


class Solution:
    def clear_path_length(self, grid):
        # Counts moves instead of cells (one less), and misses blocked end cells.
        n = len(grid)
        if grid[0][0]:
            return -1
        dist = {(0, 0): 0}
        queue = deque([(0, 0)])
        while queue:
            r, c = queue.popleft()
            if (r, c) == (n - 1, n - 1):
                return dist[(r, c)]
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    y, x = r + dr, c + dc
                    if 0 <= y < n and 0 <= x < n and grid[y][x] == 0 and (y, x) not in dist:
                        dist[(y, x)] = dist[(r, c)] + 1
                        queue.append((y, x))
        return -1
