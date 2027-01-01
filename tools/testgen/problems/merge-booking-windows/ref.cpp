#include <algorithm>
#include <vector>
class Solution {
public:
    std::vector<int> mergeBookings(std::vector<std::vector<int>>& bookings) {
        std::vector<std::vector<int>> sorted = bookings;
        std::sort(sorted.begin(), sorted.end());
        std::vector<int> out;
        for (const auto& w : sorted) {
            if (!out.empty() && w[0] <= out.back()) {
                out.back() = std::max(out.back(), w[1]);
            } else {
                out.push_back(w[0]);
                out.push_back(w[1]);
            }
        }
        return out;
    }
};
