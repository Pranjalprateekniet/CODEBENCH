#include <string>
class Solution {
public:
    std::string longestMirror(std::string s) {
        int n = s.size(), bestStart = 0, bestLen = 1;
        for (int centre = 0; centre < 2 * n - 1; ++centre) {
            int lo = centre / 2, hi = (centre + 1) / 2;
            while (lo >= 0 && hi < n && s[lo] == s[hi]) { lo--; hi++; }
            int length = hi - lo - 1, start = lo + 1;
            if (length > bestLen || (length == bestLen && start < bestStart)) {
                bestStart = start;
                bestLen = length;
            }
        }
        return s.substr(bestStart, bestLen);
    }
};
