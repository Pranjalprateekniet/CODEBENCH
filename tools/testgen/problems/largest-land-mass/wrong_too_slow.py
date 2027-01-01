class Solution:
    def largest_land_mass(self, grid):
        # Naive: flood fill afresh from every land cell, O(land cells * mass size).
        rows, cols, best = len(grid), len(grid[0]), 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != 1:
                    continue
                seen, stack = {(r, c)}, [(r, c)]
                while stack:
                    y, x = stack.pop()
                    for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                        if 0 <= ny < rows and 0 <= nx < cols and grid[ny][nx] == 1 and (ny, nx) not in seen:
                            seen.add((ny, nx))
                            stack.append((ny, nx))
                best = max(best, len(seen))
        return best
