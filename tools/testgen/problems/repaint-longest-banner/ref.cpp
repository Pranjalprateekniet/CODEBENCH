#include <algorithm>
#include <string>
class Solution {
public:
    int longestRepaint(std::string panels, int k) {
        int counts[26] = {0};
        int top = 0, lo = 0, best = 0;
        for (int hi = 0; hi < (int)panels.size(); ++hi) {
            top = std::max(top, ++counts[panels[hi] - 'A']);
            while (hi - lo + 1 - top > k) counts[panels[lo++] - 'A']--;
            best = std::max(best, hi - lo + 1);
        }
        return best;
    }
};
