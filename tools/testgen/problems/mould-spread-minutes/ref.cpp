#include <queue>
#include <utility>
#include <vector>
class Solution {
public:
    int mouldMinutes(std::vector<std::vector<int>>& grid) {
        int rows = grid.size(), cols = grid[0].size(), fresh = 0, minutes = 0;
        std::vector<std::vector<int>> state = grid;
        std::queue<std::pair<int, int>> queue;
        for (int r = 0; r < rows; ++r)
            for (int c = 0; c < cols; ++c) {
                if (state[r][c] == 2) queue.push({r, c});
                else if (state[r][c] == 1) fresh++;
            }
        const int dy[] = {-1, 1, 0, 0}, dx[] = {0, 0, -1, 1};
        while (!queue.empty() && fresh > 0) {
            minutes++;
            for (size_t k = queue.size(); k > 0; --k) {
                auto [r, c] = queue.front();
                queue.pop();
                for (int d = 0; d < 4; ++d) {
                    int y = r + dy[d], x = c + dx[d];
                    if (y >= 0 && y < rows && x >= 0 && x < cols && state[y][x] == 1) {
                        state[y][x] = 2;
                        fresh--;
                        queue.push({y, x});
                    }
                }
            }
        }
        return fresh > 0 ? -1 : minutes;
    }
};
