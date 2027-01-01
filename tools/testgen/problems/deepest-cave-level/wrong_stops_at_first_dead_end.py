class Solution:
    def cave_depth(self, root):
        # Breadth-first, but returns at the first dead end: the shallowest one.
        depth, level = 0, [root] if root is not None else []
        while level:
            depth += 1
            if any(n.left is None and n.right is None for n in level):
                return depth
            level = [c for n in level for c in (n.left, n.right) if c is not None]
        return depth
