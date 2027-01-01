#include <string>
#include <vector>
class Solution {
public:
    int evaluate(std::string s) {
        std::vector<int> stack;
        long long num = 0;
        char op = '+';
        for (size_t i = 0; i < s.size(); ++i) {
            char ch = s[i];
            if (ch >= '0' && ch <= '9') num = num * 10 + (ch - '0');
            if (ch == '+' || ch == '-' || ch == '*' || ch == '/' || i + 1 == s.size()) {
                int n = (int)num;
                if (op == '+') stack.push_back(n);
                else if (op == '-') stack.push_back(-n);
                else if (op == '*') stack.back() *= n;
                else stack.back() /= n;
                op = ch;
                num = 0;
            }
        }
        long long total = 0;
        for (int v : stack) total += v;
        return (int)total;
    }
};
