#include <string>
class Solution {
public:
    int firstSoloIndex(std::string s) {
        int counts[26] = {0};
        for (char c : s) counts[c - 'a']++;
        for (size_t i = 0; i < s.size(); ++i) {
            if (counts[s[i] - 'a'] == 1) return (int)i;
        }
        return -1;
    }
};
