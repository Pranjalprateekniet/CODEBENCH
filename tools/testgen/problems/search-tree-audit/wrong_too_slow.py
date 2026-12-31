class Solution:
    def is_search_tree(self, root):
        # Naive: for every node, collect both whole subtrees and compare, O(n * depth).
        def values(node):
            out, stack = [], [node] if node else []
            while stack:
                n = stack.pop()
                out.append(n.val)
                stack.extend(c for c in (n.left, n.right) if c is not None)
            return out

        stack = [root]
        while stack:
            n = stack.pop()
            if any(v >= n.val for v in values(n.left)) or any(v <= n.val for v in values(n.right)):
                return False
            stack.extend(c for c in (n.left, n.right) if c is not None)
        return True
