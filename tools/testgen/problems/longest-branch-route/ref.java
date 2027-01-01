import java.util.*;
class Solution {
    public int longestRoute(TreeNode root) {
        Map<TreeNode, Integer> height = new HashMap<>();
        Deque<TreeNode> stack = new ArrayDeque<>();
        Deque<Boolean> done = new ArrayDeque<>();
        stack.push(root);
        done.push(false);
        int best = 0;
        while (!stack.isEmpty()) {
            TreeNode node = stack.pop();
            boolean finished = done.pop();
            if (finished) {
                int lh = node.left == null ? 0 : height.get(node.left);
                int rh = node.right == null ? 0 : height.get(node.right);
                best = Math.max(best, lh + rh);
                height.put(node, 1 + Math.max(lh, rh));
            } else {
                stack.push(node);
                done.push(true);
                if (node.left != null) { stack.push(node.left); done.push(false); }
                if (node.right != null) { stack.push(node.right); done.push(false); }
            }
        }
        return best;
    }
}
