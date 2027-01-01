#include <queue>
#include <utility>
#include <vector>
class Solution {
public:
    int clearPathLength(std::vector<std::vector<int>>& grid) {
        int n = grid.size();
        if (grid[0][0] == 1 || grid[n - 1][n - 1] == 1) return -1;
        std::vector<std::vector<int>> dist(n, std::vector<int>(n, 0));
        dist[0][0] = 1;
        std::queue<std::pair<int, int>> queue;
        queue.push({0, 0});
        while (!queue.empty()) {
            auto [r, c] = queue.front();
            queue.pop();
            if (r == n - 1 && c == n - 1) return dist[r][c];
            for (int dr = -1; dr <= 1; ++dr)
                for (int dc = -1; dc <= 1; ++dc) {
                    int y = r + dr, x = c + dc;
                    if (y >= 0 && y < n && x >= 0 && x < n && grid[y][x] == 0 && dist[y][x] == 0) {
                        dist[y][x] = dist[r][c] + 1;
                        queue.push({y, x});
                    }
                }
        }
        return -1;
    }
};
