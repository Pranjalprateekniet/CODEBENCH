#include <queue>
#include <vector>
class Solution {
public:
    std::vector<int> eastView(TreeNode* root) {
        std::vector<int> view;
        std::queue<TreeNode*> queue;
        if (root != nullptr) queue.push(root);
        while (!queue.empty()) {
            size_t size = queue.size();
            for (size_t i = 0; i < size; ++i) {
                TreeNode* node = queue.front();
                queue.pop();
                if (i == size - 1) view.push_back(node->val);
                if (node->left != nullptr) queue.push(node->left);
                if (node->right != nullptr) queue.push(node->right);
            }
        }
        return view;
    }
};
