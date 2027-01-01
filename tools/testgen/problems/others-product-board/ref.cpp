#include <vector>
class Solution {
public:
    std::vector<int> othersProduct(std::vector<int>& tiles) {
        int n = tiles.size();
        std::vector<int> answer(n);
        int left = 1;
        for (int i = 0; i < n; ++i) { answer[i] = left; left *= tiles[i]; }
        int right = 1;
        for (int i = n - 1; i >= 0; --i) { answer[i] *= right; right *= tiles[i]; }
        return answer;
    }
};
