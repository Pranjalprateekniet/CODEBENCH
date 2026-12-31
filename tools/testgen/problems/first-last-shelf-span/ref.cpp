#include <algorithm>
#include <vector>
class Solution {
public:
    std::vector<int> labelSpan(std::vector<int>& labels, int target) {
        auto lo = std::lower_bound(labels.begin(), labels.end(), target);
        if (lo == labels.end() || *lo != target) return {-1, -1};
        auto hi = std::upper_bound(labels.begin(), labels.end(), target);
        return {(int)(lo - labels.begin()), (int)(hi - labels.begin()) - 1};
    }
};
