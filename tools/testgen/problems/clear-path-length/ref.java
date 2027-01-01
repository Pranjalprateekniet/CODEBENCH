import java.util.*;
class Solution {
    public int clearPathLength(int[][] grid) {
        int n = grid.length;
        if (grid[0][0] == 1 || grid[n - 1][n - 1] == 1) return -1;
        int[][] dist = new int[n][n];
        dist[0][0] = 1;
        ArrayDeque<int[]> queue = new ArrayDeque<>();
        queue.add(new int[]{0, 0});
        while (!queue.isEmpty()) {
            int[] cell = queue.poll();
            int r = cell[0], c = cell[1];
            if (r == n - 1 && c == n - 1) return dist[r][c];
            for (int dr = -1; dr <= 1; dr++)
                for (int dc = -1; dc <= 1; dc++) {
                    int y = r + dr, x = c + dc;
                    if (y >= 0 && y < n && x >= 0 && x < n && grid[y][x] == 0 && dist[y][x] == 0) {
                        dist[y][x] = dist[r][c] + 1;
                        queue.add(new int[]{y, x});
                    }
                }
        }
        return -1;
    }
}
