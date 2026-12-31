class Solution:
    def kth_smallest(self, root, k):
        values, stack = [], [root]
        while stack:
            n = stack.pop()
            values.append(n.val)
            stack.extend(c for c in (n.left, n.right) if c is not None)
        return sorted(values)[k - 1]
