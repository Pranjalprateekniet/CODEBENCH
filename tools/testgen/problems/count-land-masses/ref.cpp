#include <utility>
#include <vector>
class Solution {
public:
    int countLandMasses(std::vector<std::vector<int>>& grid) {
        int rows = grid.size(), cols = grid[0].size();
        std::vector<std::vector<bool>> seen(rows, std::vector<bool>(cols, false));
        const int dy[] = {-1, 1, 0, 0}, dx[] = {0, 0, -1, 1};
        std::vector<std::pair<int, int>> stack;
        int masses = 0;
        for (int r = 0; r < rows; ++r) {
            for (int c = 0; c < cols; ++c) {
                if (grid[r][c] != 1 || seen[r][c]) continue;
                ++masses;
                seen[r][c] = true;
                stack.push_back({r, c});
                while (!stack.empty()) {
                    auto [y, x] = stack.back();
                    stack.pop_back();
                    for (int d = 0; d < 4; ++d) {
                        int ny = y + dy[d], nx = x + dx[d];
                        if (ny >= 0 && ny < rows && nx >= 0 && nx < cols && grid[ny][nx] == 1 && !seen[ny][nx]) {
                            seen[ny][nx] = true;
                            stack.push_back({ny, nx});
                        }
                    }
                }
            }
        }
        return masses;
    }
};
