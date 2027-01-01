#include <vector>
class Solution {
public:
    int loopStart(std::vector<int>& charge, std::vector<int>& drain) {
        long long total = 0, tank = 0;
        int start = 0;
        for (int i = 0; i < (int)charge.size(); ++i) {
            int diff = charge[i] - drain[i];
            total += diff;
            tank += diff;
            if (tank < 0) { start = i + 1; tank = 0; }
        }
        return total >= 0 ? start : -1;
    }
};
