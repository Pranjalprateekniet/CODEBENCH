#include <vector>
class Solution {
public:
    std::vector<int> survivingBarges(std::vector<int>& barges) {
        std::vector<int> stack;
        for (int b : barges) {
            bool alive = true;
            while (alive && b < 0 && !stack.empty() && stack.back() > 0) {
                if (stack.back() < -b) { stack.pop_back(); continue; }
                if (stack.back() == -b) stack.pop_back();
                alive = false;
            }
            if (alive) stack.push_back(b);
        }
        return stack;
    }
};
