#include <algorithm>
#include <vector>
class Solution {
public:
    int shortestRun(int target, std::vector<int>& donations) {
        int n = donations.size(), best = n + 1, lo = 0;
        long long total = 0;
        for (int hi = 0; hi < n; ++hi) {
            total += donations[hi];
            while (total >= target) {
                best = std::min(best, hi - lo + 1);
                total -= donations[lo++];
            }
        }
        return best > n ? 0 : best;
    }
};
