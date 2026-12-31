class Solution:
    def in_ledger(self, grid: list[list[int]], target: int) -> bool:
        cols = len(grid[0])
        lo, hi = 0, len(grid) * cols - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            v = grid[mid // cols][mid % cols]
            if v == target:
                return True
            if v < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return False
