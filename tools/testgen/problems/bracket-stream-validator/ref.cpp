#include <stack>
#include <string>
class Solution {
public:
    bool isValidBrackets(std::string tokens) {
        std::stack<char> st;
        for (char c : tokens) {
            if (c == '(' || c == '[' || c == '{') st.push(c);
            else {
                if (st.empty()) return false;
                char o = st.top(); st.pop();
                if ((c == ')' && o != '(') || (c == ']' && o != '[') || (c == '}' && o != '{')) return false;
            }
        }
        return st.empty();
    }
};
