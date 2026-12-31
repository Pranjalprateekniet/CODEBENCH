class Solution:
    def is_search_tree(self, root):
        # In-order walk that accepts equal neighbours (non-decreasing, not strict).
        stack, node, prev = [], root, None
        while stack or node is not None:
            while node is not None:
                stack.append(node)
                node = node.left
            node = stack.pop()
            if prev is not None and node.val < prev:
                return False
            prev = node.val
            node = node.right
        return True
