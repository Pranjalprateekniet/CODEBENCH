class Solution:
    def clear_path_length(self, grid):
        # Naive: relax every cell until nothing changes, O(cells * route length).
        n, inf = len(grid), float("inf")
        if grid[0][0] or grid[-1][-1]:
            return -1
        dist = [[inf] * n for _ in range(n)]
        dist[0][0] = 1
        changed = True
        while changed:
            changed = False
            for r in range(n):
                for c in range(n):
                    if grid[r][c]:
                        continue
                    for dr in (-1, 0, 1):
                        for dc in (-1, 0, 1):
                            y, x = r + dr, c + dc
                            if 0 <= y < n and 0 <= x < n and dist[y][x] + 1 < dist[r][c]:
                                dist[r][c] = dist[y][x] + 1
                                changed = True
        return -1 if dist[-1][-1] == inf else dist[-1][-1]
