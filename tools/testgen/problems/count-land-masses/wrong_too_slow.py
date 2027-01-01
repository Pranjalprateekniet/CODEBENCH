class Solution:
    def count_land_masses(self, grid):
        # Naive: flood fill afresh from every land cell and count the cell only if it is
        # the first cell of its mass in row-major order. O(land cells * mass size).
        rows, cols = len(grid), len(grid[0])
        masses = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != 1:
                    continue
                seen, stack, first = {(r, c)}, [(r, c)], True
                while stack and first:
                    y, x = stack.pop()
                    if (y, x) < (r, c):
                        first = False
                    for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                        if 0 <= ny < rows and 0 <= nx < cols and grid[ny][nx] == 1 and (ny, nx) not in seen:
                            seen.add((ny, nx))
                            stack.append((ny, nx))
                masses += first
        return masses
