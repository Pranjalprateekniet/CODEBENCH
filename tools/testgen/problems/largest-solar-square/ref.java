class Solution {
    public int largestSquare(int[][] grid) {
        int cols = grid[0].length, best = 0;
        int[] prev = new int[cols + 1];
        for (int[] row : grid) {
            int[] cur = new int[cols + 1];
            for (int j = 0; j < cols; j++) {
                if (row[j] == 1) {
                    cur[j + 1] = 1 + Math.min(Math.min(prev[j], prev[j + 1]), cur[j]);
                    best = Math.max(best, cur[j + 1]);
                }
            }
            prev = cur;
        }
        return best * best;
    }
}
