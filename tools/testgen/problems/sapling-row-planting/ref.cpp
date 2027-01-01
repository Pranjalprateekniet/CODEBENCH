#include <vector>
class Solution {
public:
    bool canPlant(std::vector<int>& plots, int n) {
        int count = 0, size = plots.size();
        bool prevPlanted = false;
        for (int i = 0; i < size; ++i) {
            if (plots[i] == 1) { prevPlanted = true; continue; }
            bool nextFree = i == size - 1 || plots[i + 1] == 0;
            if (!prevPlanted && nextFree) { count++; prevPlanted = true; }
            else prevPlanted = false;
        }
        return count >= n;
    }
};
