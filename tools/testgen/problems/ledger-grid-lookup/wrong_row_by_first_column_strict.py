from bisect import bisect_left


class Solution:
    def in_ledger(self, grid, target):
        # Picks the row whose first value is below the target (strictly), skipping the
        # row that starts with the target itself.
        firsts = [row[0] for row in grid]
        r = bisect_left(firsts, target) - 1
        if r < 0:
            return False
        return target in grid[r]
