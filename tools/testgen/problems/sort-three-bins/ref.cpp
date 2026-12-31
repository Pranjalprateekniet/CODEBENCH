#include <utility>
#include <vector>
class Solution {
public:
    std::vector<int> sortBins(std::vector<int>& items) {
        std::vector<int> out = items;
        int lo = 0, mid = 0, hi = (int)out.size() - 1;
        while (mid <= hi) {
            if (out[mid] == 0) std::swap(out[lo++], out[mid++]);
            else if (out[mid] == 1) mid++;
            else std::swap(out[mid], out[hi--]);
        }
        return out;
    }
};
