#include <algorithm>
#include <vector>
class Solution {
public:
    int bestStreak(std::vector<int>& profits) {
        int best = profits[0], cur = profits[0];
        for (size_t i = 1; i < profits.size(); ++i) {
            cur = std::max(profits[i], cur + profits[i]);
            best = std::max(best, cur);
        }
        return best;
    }
};
