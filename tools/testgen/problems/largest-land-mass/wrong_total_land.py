class Solution:
    def largest_land_mass(self, grid):
        # Counts every land cell, as if all land were one mass.
        return sum(sum(row) for row in grid)
