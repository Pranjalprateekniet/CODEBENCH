class Solution:
    def cave_depth(self, root):
        # Depth-first with an explicit stack of (node, depth) pairs.
        best, stack = 0, [(root, 1)] if root is not None else []
        while stack:
            node, d = stack.pop()
            best = max(best, d)
            for child in (node.left, node.right):
                if child is not None:
                    stack.append((child, d + 1))
        return best
