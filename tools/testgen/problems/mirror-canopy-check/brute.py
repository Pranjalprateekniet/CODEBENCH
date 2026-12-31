class Solution:
    def is_mirror_canopy(self, root):
        # Build an explicit reflected copy, then compare the two trees node by node.
        def reflect(node):
            if node is None:
                return None
            return TreeNode(node.val, reflect(node.right), reflect(node.left))

        def same(a, b):
            if a is None or b is None:
                return a is b
            return a.val == b.val and same(a.left, b.left) and same(a.right, b.right)

        return same(root, reflect(root))
