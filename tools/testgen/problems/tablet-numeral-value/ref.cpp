#include <string>
class Solution {
    static int worth(char c) {
        switch (c) {
            case 'I': return 1;
            case 'V': return 5;
            case 'X': return 10;
            case 'L': return 50;
            case 'C': return 100;
            case 'D': return 500;
            default: return 1000;
        }
    }

public:
    int tabletValue(std::string s) {
        int total = 0;
        for (size_t i = 0; i < s.size(); ++i) {
            int w = worth(s[i]);
            if (i + 1 < s.size() && w < worth(s[i + 1])) total -= w;
            else total += w;
        }
        return total;
    }
};
