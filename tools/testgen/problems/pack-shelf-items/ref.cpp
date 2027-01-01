#include <vector>
class Solution {
public:
    std::vector<int> packShelf(std::vector<int>& slots) {
        std::vector<int> out(slots.size(), 0);
        size_t write = 0;
        for (int value : slots) {
            if (value != 0) out[write++] = value;
        }
        return out;
    }
};
