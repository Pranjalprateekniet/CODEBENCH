import java.util.*;
class Solution {
    public int nearestSharedAncestor(TreeNode root, int p, int q) {
        Map<Integer, Integer> parent = new HashMap<>();
        parent.put(root.val, null);
        ArrayDeque<TreeNode> stack = new ArrayDeque<>();
        stack.push(root);
        while (!stack.isEmpty()) {
            TreeNode node = stack.pop();
            for (TreeNode child : new TreeNode[]{node.left, node.right}) {
                if (child != null) {
                    parent.put(child.val, node.val);
                    stack.push(child);
                }
            }
        }
        Set<Integer> aboveP = new HashSet<>();
        for (Integer label = p; label != null; label = parent.get(label)) aboveP.add(label);
        Integer label = q;
        while (!aboveP.contains(label)) label = parent.get(label);
        return label;
    }
}
