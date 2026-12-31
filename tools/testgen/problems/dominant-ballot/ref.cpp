#include <vector>
class Solution {
public:
    int dominantBallot(std::vector<int>& votes) {
        int candidate = votes[0], count = 0;
        for (int v : votes) {
            if (count == 0) candidate = v;
            count += v == candidate ? 1 : -1;
        }
        return candidate;
    }
};
