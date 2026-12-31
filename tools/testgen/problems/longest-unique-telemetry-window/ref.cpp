#include <algorithm>
#include <string>
#include <unordered_map>
class Solution {
public:
    int longestUniqueWindow(std::string events) {
        std::unordered_map<char, int> last;
        int left = 0, best = 0;
        for (int r = 0; r < (int)events.size(); ++r) {
            char c = events[r];
            if (last.count(c) && last[c] >= left) left = last[c] + 1;
            last[c] = r;
            best = std::max(best, r - left + 1);
        }
        return best;
    }
};
