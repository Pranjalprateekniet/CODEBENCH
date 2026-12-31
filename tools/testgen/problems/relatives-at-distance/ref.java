import java.util.*;
class Solution {
    public int[] atDistance(TreeNode root, int target, int k) {
        Map<TreeNode, List<TreeNode>> adj = new HashMap<>();
        adj.put(root, new ArrayList<>());
        Deque<TreeNode> stack = new ArrayDeque<>();
        stack.push(root);
        TreeNode start = null;
        while (!stack.isEmpty()) {
            TreeNode node = stack.pop();
            if (node.val == target) start = node;
            for (TreeNode child : new TreeNode[]{node.left, node.right}) {
                if (child == null) continue;
                adj.get(node).add(child);
                adj.put(child, new ArrayList<>(List.of(node)));
                stack.push(child);
            }
        }
        List<TreeNode> frontier = new ArrayList<>(List.of(start));
        Set<TreeNode> seen = new HashSet<>(frontier);
        for (int step = 0; step < k && !frontier.isEmpty(); step++) {
            List<TreeNode> next = new ArrayList<>();
            for (TreeNode node : frontier)
                for (TreeNode other : adj.get(node))
                    if (seen.add(other)) next.add(other);
            frontier = next;
        }
        int[] out = new int[frontier.size()];
        for (int i = 0; i < out.length; i++) out[i] = frontier.get(i).val;
        return out;
    }
}
