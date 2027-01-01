class Solution:
    def longest_route(self, root):
        # Assumes the longest route always passes through the root.
        def height(node):
            h, level = 0, [node] if node else []
            while level:
                h += 1
                level = [c for n in level for c in (n.left, n.right) if c is not None]
            return h
        return height(root.left) + height(root.right)
