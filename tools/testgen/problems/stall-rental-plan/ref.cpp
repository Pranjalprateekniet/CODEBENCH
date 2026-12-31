#include <algorithm>
#include <vector>
class Solution {
public:
    int bestRental(std::vector<int>& footfall) {
        int take = 0, skip = 0;
        for (int f : footfall) {
            int newTake = skip + f;
            skip = std::max(skip, take);
            take = newTake;
        }
        return std::max(take, skip);
    }
};
