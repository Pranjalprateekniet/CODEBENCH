class Solution:
    def cave_depth(self, root: "TreeNode | None") -> int:
        depth, level = 0, [root] if root is not None else []
        while level:
            depth += 1
            level = [c for node in level for c in (node.left, node.right) if c is not None]
        return depth
