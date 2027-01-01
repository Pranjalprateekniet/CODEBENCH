#include <unordered_map>
#include <unordered_set>
#include <vector>
class Solution {
public:
    int nearestSharedAncestor(TreeNode* root, int p, int q) {
        std::unordered_map<int, TreeNode*> parent;
        std::unordered_map<int, TreeNode*> nodeOf;
        parent[root->val] = nullptr;
        nodeOf[root->val] = root;
        std::vector<TreeNode*> stack = {root};
        while (!stack.empty()) {
            TreeNode* node = stack.back();
            stack.pop_back();
            for (TreeNode* child : {node->left, node->right}) {
                if (child != nullptr) {
                    parent[child->val] = node;
                    nodeOf[child->val] = child;
                    stack.push_back(child);
                }
            }
        }
        std::unordered_set<TreeNode*> aboveP;
        for (TreeNode* n = nodeOf[p]; n != nullptr; n = parent[n->val]) aboveP.insert(n);
        TreeNode* n = nodeOf[q];
        while (!aboveP.count(n)) n = parent[n->val];
        return n->val;
    }
};
