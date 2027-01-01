#include <algorithm>
#include <vector>
class Solution {
public:
    int largestSquare(std::vector<std::vector<int>>& grid) {
        int cols = grid[0].size(), best = 0;
        std::vector<int> prev(cols + 1, 0);
        for (auto& row : grid) {
            std::vector<int> cur(cols + 1, 0);
            for (int j = 0; j < cols; ++j) {
                if (row[j] == 1) {
                    cur[j + 1] = 1 + std::min({prev[j], prev[j + 1], cur[j]});
                    best = std::max(best, cur[j + 1]);
                }
            }
            prev = cur;
        }
        return best * best;
    }
};
