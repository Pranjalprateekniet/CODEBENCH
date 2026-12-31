class Solution:
    def longest_route(self, root):
        # Naive: for every node, measure both subtree heights with fresh traversals.
        # O(n * height), quadratic on a deep tree.
        def height(node):
            h, level = 0, [node] if node else []
            while level:
                h += 1
                level = [c for n in level for c in (n.left, n.right) if c is not None]
            return h
        best, stack = 0, [root]
        while stack:
            node = stack.pop()
            best = max(best, height(node.left) + height(node.right))
            stack.extend(c for c in (node.left, node.right) if c is not None)
        return best
