#include <algorithm>
#include <vector>
class Solution {
public:
    int rainCaught(std::vector<int>& heights) {
        int lo = 0, hi = (int)heights.size() - 1, leftMax = 0, rightMax = 0, total = 0;
        while (lo < hi) {
            if (heights[lo] <= heights[hi]) {
                leftMax = std::max(leftMax, heights[lo]);
                total += leftMax - heights[lo++];
            } else {
                rightMax = std::max(rightMax, heights[hi]);
                total += rightMax - heights[hi--];
            }
        }
        return total;
    }
};
