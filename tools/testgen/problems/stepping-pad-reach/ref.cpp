#include <algorithm>
#include <vector>
class Solution {
public:
    bool canReachEnd(std::vector<int>& pads) {
        int reach = 0;
        for (int i = 0; i < (int)pads.size(); ++i) {
            if (i > reach) return false;
            reach = std::max(reach, i + pads[i]);
        }
        return true;
    }
};
