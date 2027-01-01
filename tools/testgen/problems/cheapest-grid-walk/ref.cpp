#include <algorithm>
#include <vector>
class Solution {
public:
    int cheapestWalk(std::vector<std::vector<int>>& grid) {
        int cols = grid[0].size();
        std::vector<int> best(cols, 0);
        for (size_t r = 0; r < grid.size(); ++r) {
            for (int c = 0; c < cols; ++c) {
                int cost = grid[r][c];
                if (r == 0 && c == 0) best[c] = cost;
                else if (r == 0) best[c] = best[c - 1] + cost;
                else if (c == 0) best[c] += cost;
                else best[c] = std::min(best[c], best[c - 1]) + cost;
            }
        }
        return best[cols - 1];
    }
};
