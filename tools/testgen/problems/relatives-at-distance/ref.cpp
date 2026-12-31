#include <unordered_map>
#include <unordered_set>
#include <vector>
class Solution {
public:
    std::vector<int> atDistance(TreeNode* root, int target, int k) {
        std::unordered_map<TreeNode*, std::vector<TreeNode*>> adj;
        adj[root];
        std::vector<TreeNode*> stack = {root};
        TreeNode* start = nullptr;
        while (!stack.empty()) {
            TreeNode* node = stack.back();
            stack.pop_back();
            if (node->val == target) start = node;
            for (TreeNode* child : {node->left, node->right}) {
                if (child == nullptr) continue;
                adj[node].push_back(child);
                adj[child].push_back(node);
                stack.push_back(child);
            }
        }
        std::vector<TreeNode*> frontier = {start};
        std::unordered_set<TreeNode*> seen = {start};
        for (int step = 0; step < k && !frontier.empty(); ++step) {
            std::vector<TreeNode*> next;
            for (TreeNode* node : frontier)
                for (TreeNode* other : adj[node])
                    if (seen.insert(other).second) next.push_back(other);
            frontier = next;
        }
        std::vector<int> out;
        for (TreeNode* node : frontier) out.push_back(node->val);
        return out;
    }
};
