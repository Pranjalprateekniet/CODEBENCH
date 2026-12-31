#include <queue>
class Solution {
public:
    int caveDepth(TreeNode* root) {
        if (root == nullptr) return 0;
        std::queue<TreeNode*> queue;
        queue.push(root);
        int depth = 0;
        while (!queue.empty()) {
            depth++;
            for (size_t k = queue.size(); k > 0; --k) {
                TreeNode* node = queue.front();
                queue.pop();
                if (node->left != nullptr) queue.push(node->left);
                if (node->right != nullptr) queue.push(node->right);
            }
        }
        return depth;
    }
};
