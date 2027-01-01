class Solution:
    def is_search_tree(self, root):
        # Only compares each node with its own children.
        stack = [root]
        while stack:
            n = stack.pop()
            if n.left is not None and n.left.val >= n.val:
                return False
            if n.right is not None and n.right.val <= n.val:
                return False
            stack.extend(c for c in (n.left, n.right) if c is not None)
        return True
