class Solution:
    def count_land_masses(self, grid):
        # A land cell starts a new mass when neither its upper nor its left neighbour is land.
        masses = 0
        for r, row in enumerate(grid):
            for c, cell in enumerate(row):
                if cell == 1:
                    up = r > 0 and grid[r - 1][c] == 1
                    left = c > 0 and row[c - 1] == 1
                    if not up and not left:
                        masses += 1
        return masses
