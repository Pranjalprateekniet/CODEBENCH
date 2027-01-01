class Solution:
    def nearest_shared_ancestor(self, root, p, q):
        # Naive: visit nodes deepest first and search each subtree for both labels.
        # O(n * subtree size), quadratic on a deep path.
        order, queue = [], [root]
        while queue:
            order.extend(queue)
            queue = [c for n in queue for c in (n.left, n.right) if c is not None]
        for node in reversed(order):
            found, stack = set(), [node]
            while stack:
                cur = stack.pop()
                if cur.val in (p, q):
                    found.add(cur.val)
                stack.extend(c for c in (cur.left, cur.right) if c is not None)
            if len(found) == 2:
                return node.val
        return root.val
