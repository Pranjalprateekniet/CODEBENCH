#include <vector>
class Solution {
public:
    std::vector<int> mergeReserved(std::vector<int>& first, int m, std::vector<int>& second, int n) {
        std::vector<int> out = first;
        int i = m - 1, j = n - 1, k = m + n - 1;
        while (j >= 0) {
            if (i >= 0 && out[i] > second[j]) out[k--] = out[i--];
            else out[k--] = second[j--];
        }
        return out;
    }
};
