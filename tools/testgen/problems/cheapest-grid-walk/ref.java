class Solution {
    public int cheapestWalk(int[][] grid) {
        int cols = grid[0].length;
        int[] best = new int[cols];
        for (int r = 0; r < grid.length; r++) {
            for (int c = 0; c < cols; c++) {
                int cost = grid[r][c];
                if (r == 0 && c == 0) best[c] = cost;
                else if (r == 0) best[c] = best[c - 1] + cost;
                else if (c == 0) best[c] += cost;
                else best[c] = Math.min(best[c], best[c - 1]) + cost;
            }
        }
        return best[cols - 1];
    }
}
