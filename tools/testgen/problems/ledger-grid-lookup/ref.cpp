#include <vector>
class Solution {
public:
    bool inLedger(std::vector<std::vector<int>>& grid, int target) {
        int cols = grid[0].size(), lo = 0, hi = (int)grid.size() * cols - 1;
        while (lo <= hi) {
            int mid = lo + (hi - lo) / 2, v = grid[mid / cols][mid % cols];
            if (v == target) return true;
            if (v < target) lo = mid + 1;
            else hi = mid - 1;
        }
        return false;
    }
};
