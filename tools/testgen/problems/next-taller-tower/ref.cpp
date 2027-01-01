#include <unordered_map>
#include <vector>
class Solution {
public:
    std::vector<int> nextTaller(std::vector<int>& queries, std::vector<int>& towers) {
        std::unordered_map<int, int> answer;
        std::vector<int> stack;
        for (int h : towers) {
            while (!stack.empty() && stack.back() < h) {
                answer[stack.back()] = h;
                stack.pop_back();
            }
            stack.push_back(h);
        }
        std::vector<int> out;
        for (int q : queries) {
            auto it = answer.find(q);
            out.push_back(it == answer.end() ? -1 : it->second);
        }
        return out;
    }
};
