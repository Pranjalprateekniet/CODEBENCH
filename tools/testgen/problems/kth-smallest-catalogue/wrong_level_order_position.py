class Solution:
    def kth_smallest(self, root, k):
        # Returns the k-th node in level order instead of sorted order.
        order, level = [], [root]
        while level:
            order.extend(n.val for n in level)
            level = [c for n in level for c in (n.left, n.right) if c is not None]
        return order[k - 1]
