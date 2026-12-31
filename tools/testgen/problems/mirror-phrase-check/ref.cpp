#include <cctype>
#include <string>
class Solution {
public:
    bool isMirrorPhrase(std::string s) {
        int lo = 0, hi = (int)s.size() - 1;
        while (lo < hi) {
            unsigned char a = s[lo], b = s[hi];
            if (!std::isalnum(a)) lo++;
            else if (!std::isalnum(b)) hi--;
            else if (std::tolower(a) != std::tolower(b)) return false;
            else { lo++; hi--; }
        }
        return true;
    }
};
