class Solution:
    def kth_smallest(self, root, k):
        # Walks right-first: returns the k-th largest.
        stack, node = [], root
        while True:
            while node is not None:
                stack.append(node)
                node = node.right
            node = stack.pop()
            k -= 1
            if k == 0:
                return node.val
            node = node.left
