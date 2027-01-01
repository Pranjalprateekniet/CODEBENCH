#include <algorithm>
#include <unordered_map>
#include <utility>
#include <vector>
class Solution {
public:
    int longestRoute(TreeNode* root) {
        std::unordered_map<TreeNode*, int> height;
        height[nullptr] = 0;
        std::vector<std::pair<TreeNode*, bool>> stack = {{root, false}};
        int best = 0;
        while (!stack.empty()) {
            auto [node, done] = stack.back();
            stack.pop_back();
            if (node == nullptr) continue;
            if (done) {
                int lh = height[node->left], rh = height[node->right];
                best = std::max(best, lh + rh);
                height[node] = 1 + std::max(lh, rh);
            } else {
                stack.push_back({node, true});
                stack.push_back({node->left, false});
                stack.push_back({node->right, false});
            }
        }
        return best;
    }
};
