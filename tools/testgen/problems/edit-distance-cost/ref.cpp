#include <algorithm>
#include <string>
#include <vector>
class Solution {
public:
    int minEditDistance(std::string source, std::string target) {
        int m = (int)source.size(), n = (int)target.size();
        std::vector<int> dp(n + 1);
        for (int j = 0; j <= n; ++j) dp[j] = j;
        for (int i = 1; i <= m; ++i) {
            int prevDiag = dp[0];
            dp[0] = i;
            for (int j = 1; j <= n; ++j) {
                int temp = dp[j];
                if (source[i - 1] == target[j - 1]) dp[j] = prevDiag;
                else dp[j] = 1 + std::min({prevDiag, dp[j], dp[j - 1]});
                prevDiag = temp;
            }
        }
        return dp[n];
    }
};
