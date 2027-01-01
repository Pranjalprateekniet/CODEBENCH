class Solution:
    def in_ledger(self, grid, target):
        # Converts the flat index with the number of rows instead of columns.
        rows, cols = len(grid), len(grid[0])
        lo, hi = 0, rows * cols - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            r, c = mid // rows, mid % rows
            if r >= rows or c >= cols:
                return False
            v = grid[r][c]
            if v == target:
                return True
            if v < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return False
