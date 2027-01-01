#include <unordered_map>
#include <vector>
class Solution {
public:
    int countTargetRuns(std::vector<int>& changes, int k) {
        std::unordered_map<int, int> seen;
        seen[0] = 1;
        int total = 0, count = 0;
        for (int c : changes) {
            total += c;
            auto it = seen.find(total - k);
            if (it != seen.end()) count += it->second;
            seen[total]++;
        }
        return count;
    }
};
