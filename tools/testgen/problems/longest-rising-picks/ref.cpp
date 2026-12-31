#include <algorithm>
#include <vector>
class Solution {
public:
    int longestRising(std::vector<int>& prices) {
        std::vector<int> tails;
        for (int p : prices) {
            auto it = std::lower_bound(tails.begin(), tails.end(), p);
            if (it == tails.end()) tails.push_back(p);
            else *it = p;
        }
        return tails.size();
    }
};
