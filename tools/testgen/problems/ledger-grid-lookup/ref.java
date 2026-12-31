class Solution {
    public boolean inLedger(int[][] grid, int target) {
        int cols = grid[0].length, lo = 0, hi = grid.length * cols - 1;
        while (lo <= hi) {
            int mid = (lo + hi) >>> 1, v = grid[mid / cols][mid % cols];
            if (v == target) return true;
            if (v < target) lo = mid + 1;
            else hi = mid - 1;
        }
        return false;
    }
}
