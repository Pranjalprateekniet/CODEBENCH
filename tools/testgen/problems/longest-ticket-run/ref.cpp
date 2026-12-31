#include <algorithm>
#include <unordered_set>
#include <vector>
class Solution {
public:
    int longestRun(std::vector<int>& tickets) {
        std::unordered_set<long long> values(tickets.begin(), tickets.end());
        int best = 0;
        for (long long v : values) {
            if (!values.count(v - 1)) {
                long long end = v;
                while (values.count(end + 1)) end++;
                best = std::max(best, (int)(end - v + 1));
            }
        }
        return best;
    }
};
