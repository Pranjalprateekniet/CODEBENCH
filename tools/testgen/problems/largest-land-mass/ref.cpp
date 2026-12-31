#include <algorithm>
#include <utility>
#include <vector>
class Solution {
public:
    int largestLandMass(std::vector<std::vector<int>>& grid) {
        int rows = grid.size(), cols = grid[0].size(), best = 0;
        std::vector<std::vector<bool>> seen(rows, std::vector<bool>(cols, false));
        const int dy[] = {-1, 1, 0, 0}, dx[] = {0, 0, -1, 1};
        std::vector<std::pair<int, int>> stack;
        for (int r = 0; r < rows; ++r) {
            for (int c = 0; c < cols; ++c) {
                if (grid[r][c] != 1 || seen[r][c]) continue;
                seen[r][c] = true;
                stack.push_back({r, c});
                int area = 0;
                while (!stack.empty()) {
                    auto [y, x] = stack.back();
                    stack.pop_back();
                    area++;
                    for (int d = 0; d < 4; ++d) {
                        int ny = y + dy[d], nx = x + dx[d];
                        if (ny >= 0 && ny < rows && nx >= 0 && nx < cols && grid[ny][nx] == 1 && !seen[ny][nx]) {
                            seen[ny][nx] = true;
                            stack.push_back({ny, nx});
                        }
                    }
                }
                best = std::max(best, area);
            }
        }
        return best;
    }
};
