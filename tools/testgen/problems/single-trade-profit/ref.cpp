#include <algorithm>
#include <vector>
class Solution {
public:
    int bestTradeProfit(std::vector<int>& prices) {
        int lowest = prices[0], best = 0;
        for (int price : prices) {
            lowest = std::min(lowest, price);
            best = std::max(best, price - lowest);
        }
        return best;
    }
};
