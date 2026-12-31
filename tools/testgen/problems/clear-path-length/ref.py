from collections import deque


class Solution:
    def clear_path_length(self, grid: list[list[int]]) -> int:
        n = len(grid)
        if grid[0][0] or grid[n - 1][n - 1]:
            return -1
        dist = [[0] * n for _ in range(n)]
        dist[0][0] = 1
        queue = deque([(0, 0)])
        while queue:
            r, c = queue.popleft()
            if (r, c) == (n - 1, n - 1):
                return dist[r][c]
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    y, x = r + dr, c + dc
                    if 0 <= y < n and 0 <= x < n and grid[y][x] == 0 and dist[y][x] == 0:
                        dist[y][x] = dist[r][c] + 1
                        queue.append((y, x))
        return -1
