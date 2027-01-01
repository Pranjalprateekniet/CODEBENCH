#include <string>
#include <utility>
#include <vector>
class Solution {
public:
    std::string expandCode(std::string s) {
        std::vector<std::pair<std::string, int>> stack;
        std::string cur;
        int num = 0;
        for (char ch : s) {
            if (ch >= '0' && ch <= '9') num = num * 10 + (ch - '0');
            else if (ch == '[') { stack.push_back({cur, num}); cur.clear(); num = 0; }
            else if (ch == ']') {
                auto [prev, k] = stack.back();
                stack.pop_back();
                for (int i = 0; i < k; ++i) prev += cur;
                cur = prev;
            } else cur.push_back(ch);
        }
        return cur;
    }
};
