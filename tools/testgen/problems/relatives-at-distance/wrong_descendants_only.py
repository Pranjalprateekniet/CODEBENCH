class Solution:
    def at_distance(self, root, target, k):
        # Only looks downward from the target, never through its parent.
        stack, start = [root], None
        while stack:
            node = stack.pop()
            if node.val == target:
                start = node
            stack.extend(c for c in (node.left, node.right) if c is not None)
        level = [start]
        for _ in range(k):
            level = [c for n in level for c in (n.left, n.right) if c is not None]
        return [n.val for n in level]
