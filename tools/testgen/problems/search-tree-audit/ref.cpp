#include <vector>
class Solution {
public:
    bool isSearchTree(TreeNode* root) {
        std::vector<TreeNode*> stack;
        TreeNode* node = root;
        bool first = true;
        long long prev = 0;
        while (!stack.empty() || node != nullptr) {
            while (node != nullptr) { stack.push_back(node); node = node->left; }
            node = stack.back();
            stack.pop_back();
            if (!first && node->val <= prev) return false;
            first = false;
            prev = node->val;
            node = node->right;
        }
        return true;
    }
};
