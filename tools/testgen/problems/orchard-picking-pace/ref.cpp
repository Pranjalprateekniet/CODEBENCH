#include <algorithm>
#include <vector>
class Solution {
public:
    int minPace(std::vector<int>& trees, int hours) {
        int lo = 1, hi = *std::max_element(trees.begin(), trees.end());
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            long long need = 0;
            for (int t : trees) need += (t + (long long)mid - 1) / mid;
            if (need <= hours) hi = mid;
            else lo = mid + 1;
        }
        return lo;
    }
};
