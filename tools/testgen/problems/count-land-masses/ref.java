import java.util.*;
class Solution {
    public int countLandMasses(int[][] grid) {
        int rows = grid.length, cols = grid[0].length;
        boolean[][] seen = new boolean[rows][cols];
        int[] dy = {-1, 1, 0, 0}, dx = {0, 0, -1, 1};
        ArrayDeque<int[]> stack = new ArrayDeque<>();
        int masses = 0;
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] != 1 || seen[r][c]) continue;
                masses++;
                seen[r][c] = true;
                stack.push(new int[]{r, c});
                while (!stack.isEmpty()) {
                    int[] cell = stack.pop();
                    for (int d = 0; d < 4; d++) {
                        int ny = cell[0] + dy[d], nx = cell[1] + dx[d];
                        if (ny >= 0 && ny < rows && nx >= 0 && nx < cols && grid[ny][nx] == 1 && !seen[ny][nx]) {
                            seen[ny][nx] = true;
                            stack.push(new int[]{ny, nx});
                        }
                    }
                }
            }
        }
        return masses;
    }
}
