class Solution:
    def east_view(self, root):
        # Follows right children only, missing levels reached only on the left.
        view, node = [], root
        while node is not None:
            view.append(node.val)
            node = node.right
        return view
