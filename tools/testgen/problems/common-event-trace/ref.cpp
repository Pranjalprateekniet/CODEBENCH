#include <algorithm>
#include <string>
#include <vector>
class Solution {
public:
    int commonTraceLength(std::string first, std::string second) {
        int n = second.size();
        std::vector<int> prev(n + 1, 0), cur(n + 1, 0);
        for (char a : first) {
            for (int j = 0; j < n; ++j) {
                cur[j + 1] = a == second[j] ? prev[j] + 1 : std::max(prev[j + 1], cur[j]);
            }
            std::swap(prev, cur);
        }
        return prev[n];
    }
};
