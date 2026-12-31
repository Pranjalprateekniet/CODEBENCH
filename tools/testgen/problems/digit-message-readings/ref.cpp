#include <string>
class Solution {
public:
    int countReadings(std::string s) {
        long long prev = 1, cur = s[0] != '0' ? 1 : 0;
        for (size_t i = 1; i < s.size(); ++i) {
            long long nxt = s[i] != '0' ? cur : 0;
            int two = (s[i - 1] - '0') * 10 + (s[i] - '0');
            if (s[i - 1] != '0' && two <= 26) nxt += prev;
            prev = cur;
            cur = nxt;
        }
        return (int)cur;
    }
};
