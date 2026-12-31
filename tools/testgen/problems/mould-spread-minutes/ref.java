import java.util.*;
class Solution {
    public int mouldMinutes(int[][] grid) {
        int rows = grid.length, cols = grid[0].length, fresh = 0, minutes = 0;
        int[][] state = new int[rows][];
        ArrayDeque<int[]> queue = new ArrayDeque<>();
        for (int r = 0; r < rows; r++) {
            state[r] = grid[r].clone();
            for (int c = 0; c < cols; c++) {
                if (state[r][c] == 2) queue.add(new int[]{r, c});
                else if (state[r][c] == 1) fresh++;
            }
        }
        int[] dy = {-1, 1, 0, 0}, dx = {0, 0, -1, 1};
        while (!queue.isEmpty() && fresh > 0) {
            minutes++;
            for (int k = queue.size(); k > 0; k--) {
                int[] cell = queue.poll();
                for (int d = 0; d < 4; d++) {
                    int y = cell[0] + dy[d], x = cell[1] + dx[d];
                    if (y >= 0 && y < rows && x >= 0 && x < cols && state[y][x] == 1) {
                        state[y][x] = 2;
                        fresh--;
                        queue.add(new int[]{y, x});
                    }
                }
            }
        }
        return fresh > 0 ? -1 : minutes;
    }
}
