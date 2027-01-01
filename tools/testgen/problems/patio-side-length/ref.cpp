#include <algorithm>
class Solution {
public:
    int patioSide(int x) {
        int lo = 0, hi = std::min(x, 46340);
        while (lo < hi) {
            int mid = lo + (hi - lo + 1) / 2;
            if (mid * mid <= x) lo = mid;
            else hi = mid - 1;
        }
        return lo;
    }
};
