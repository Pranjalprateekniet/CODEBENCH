#include <algorithm>
#include <vector>
class Solution {
public:
    std::vector<int> nextCombination(std::vector<int>& dials) {
        std::vector<int> out = dials;
        int i = (int)out.size() - 2;
        while (i >= 0 && out[i] >= out[i + 1]) i--;
        if (i >= 0) {
            int j = (int)out.size() - 1;
            while (out[j] <= out[i]) j--;
            std::swap(out[i], out[j]);
        }
        std::reverse(out.begin() + (i + 1), out.end());
        return out;
    }
};
