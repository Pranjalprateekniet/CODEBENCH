import java.util.*;
class Solution {
    public int largestLandMass(int[][] grid) {
        int rows = grid.length, cols = grid[0].length, best = 0;
        boolean[][] seen = new boolean[rows][cols];
        int[] dy = {-1, 1, 0, 0}, dx = {0, 0, -1, 1};
        ArrayDeque<int[]> stack = new ArrayDeque<>();
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] != 1 || seen[r][c]) continue;
                seen[r][c] = true;
                stack.push(new int[]{r, c});
                int area = 0;
                while (!stack.isEmpty()) {
                    int[] cell = stack.pop();
                    area++;
                    for (int d = 0; d < 4; d++) {
                        int y = cell[0] + dy[d], x = cell[1] + dx[d];
                        if (y >= 0 && y < rows && x >= 0 && x < cols && grid[y][x] == 1 && !seen[y][x]) {
                            seen[y][x] = true;
                            stack.push(new int[]{y, x});
                        }
                    }
                }
                best = Math.max(best, area);
            }
        }
        return best;
    }
}
