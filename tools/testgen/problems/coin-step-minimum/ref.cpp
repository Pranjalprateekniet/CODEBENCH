#include <algorithm>
#include <vector>
class Solution {
public:
    int minCoins(std::vector<int>& coins, int amount) {
        int inf = amount + 1;
        std::vector<int> dp(amount + 1, inf);
        dp[0] = 0;
        for (int c : coins) {
            for (int a = c; a <= amount; ++a) {
                dp[a] = std::min(dp[a], dp[a - c] + 1);
            }
        }
        return dp[amount] > amount ? -1 : dp[amount];
    }
};
