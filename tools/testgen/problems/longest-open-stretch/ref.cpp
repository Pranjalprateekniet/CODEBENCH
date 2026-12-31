#include <algorithm>
#include <vector>
class Solution {
public:
    int longestOpen(std::vector<int>& fronts, int k) {
        int lo = 0, zeros = 0, best = 0;
        for (int hi = 0; hi < (int)fronts.size(); ++hi) {
            if (fronts[hi] == 0) zeros++;
            while (zeros > k) if (fronts[lo++] == 0) zeros--;
            best = std::max(best, hi - lo + 1);
        }
        return best;
    }
};
