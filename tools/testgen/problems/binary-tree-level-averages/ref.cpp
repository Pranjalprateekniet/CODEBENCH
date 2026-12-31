#include <queue>
#include <vector>
class Solution {
public:
    std::vector<double> levelAverages(TreeNode* root) {
        std::vector<double> out;
        if (!root) return out;
        std::queue<TreeNode*> q;
        q.push(root);
        while (!q.empty()) {
            int n = (int)q.size();
            double sum = 0.0;
            for (int i = 0; i < n; ++i) {
                TreeNode* cur = q.front(); q.pop();
                sum += cur->val;
                if (cur->left) q.push(cur->left);
                if (cur->right) q.push(cur->right);
            }
            out.push_back(sum / n);
        }
        return out;
    }
};
