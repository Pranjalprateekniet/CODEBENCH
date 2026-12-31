#include <algorithm>
#include <vector>
class Solution {
public:
    int maxContainerVolume(std::vector<int>& heights) {
        int l = 0, r = (int)heights.size() - 1, best = 0;
        while (l < r) {
            int h = std::min(heights[l], heights[r]);
            best = std::max(best, h * (r - l));
            if (heights[l] < heights[r]) ++l;
            else --r;
        }
        return best;
    }
};
