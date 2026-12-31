class Solution:
    def in_ledger(self, grid, target):
        return any(target in row for row in grid)
