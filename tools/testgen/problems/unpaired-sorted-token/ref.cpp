#include <vector>
class Solution {
public:
    int unpairedToken(std::vector<int>& tokens) {
        int lo = 0, hi = (int)tokens.size() - 1;
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            if (mid % 2 == 1) mid--;
            if (tokens[mid] == tokens[mid + 1]) lo = mid + 2;
            else hi = mid;
        }
        return tokens[lo];
    }
};
