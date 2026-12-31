import java.util.*;
class Solution {
    public boolean isSearchTree(TreeNode root) {
        Deque<TreeNode> stack = new ArrayDeque<>();
        TreeNode node = root;
        long prev = Long.MIN_VALUE;
        boolean first = true;
        while (!stack.isEmpty() || node != null) {
            while (node != null) { stack.push(node); node = node.left; }
            node = stack.pop();
            if (!first && node.val <= prev) return false;
            first = false;
            prev = node.val;
            node = node.right;
        }
        return true;
    }
}
