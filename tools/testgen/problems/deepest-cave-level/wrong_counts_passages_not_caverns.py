class Solution:
    def cave_depth(self, root):
        # Counts edges on the path instead of caverns.
        depth, level = 0, [root] if root is not None else []
        while level:
            depth += 1
            level = [c for n in level for c in (n.left, n.right) if c is not None]
        return max(0, depth - 1)
