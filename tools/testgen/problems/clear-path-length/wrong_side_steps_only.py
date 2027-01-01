from collections import deque


class Solution:
    def clear_path_length(self, grid):
        # Moves only up, down, left and right.
        n = len(grid)
        if grid[0][0] or grid[-1][-1]:
            return -1
        dist = {(0, 0): 1}
        queue = deque([(0, 0)])
        while queue:
            r, c = queue.popleft()
            if (r, c) == (n - 1, n - 1):
                return dist[(r, c)]
            for y, x in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= y < n and 0 <= x < n and grid[y][x] == 0 and (y, x) not in dist:
                    dist[(y, x)] = dist[(r, c)] + 1
                    queue.append((y, x))
        return -1
