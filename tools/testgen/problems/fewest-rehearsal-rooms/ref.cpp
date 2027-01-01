#include <algorithm>
#include <vector>
class Solution {
public:
    int fewestRooms(std::vector<std::vector<int>>& bookings) {
        std::vector<int> starts, ends;
        for (auto& b : bookings) { starts.push_back(b[0]); ends.push_back(b[1]); }
        std::sort(starts.begin(), starts.end());
        std::sort(ends.begin(), ends.end());
        int rooms = 0, best = 0;
        size_t j = 0;
        for (size_t i = 0; i < starts.size(); ++i) {
            while (j < ends.size() && ends[j] <= starts[i]) { rooms--; j++; }
            rooms++;
            best = std::max(best, rooms);
        }
        return best;
    }
};
