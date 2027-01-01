class Solution:
    def nearest_shared_ancestor(self, root, p, q):
        # Treats the tree as a search tree: walk down until p and q split.
        node = root
        while node is not None:
            if p < node.val and q < node.val and node.left is not None:
                node = node.left
            elif p > node.val and q > node.val and node.right is not None:
                node = node.right
            else:
                return node.val
        return root.val
