#include <vector>
class Solution {
public:
    int countCheapRuns(std::vector<int>& prices, int k) {
        if (k <= 1) return 0;
        long long prod = 1;
        int lo = 0, count = 0;
        for (int hi = 0; hi < (int)prices.size(); ++hi) {
            prod *= prices[hi];
            while (prod >= k) prod /= prices[lo++];
            count += hi - lo + 1;
        }
        return count;
    }
};
