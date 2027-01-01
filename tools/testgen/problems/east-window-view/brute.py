class Solution:
    def east_view(self, root):
        # Depth-first, right child first: the first node seen at each depth is visible.
        view, stack = [], [(root, 0)] if root is not None else []
        while stack:
            node, depth = stack.pop()
            if depth == len(view):
                view.append(node.val)
            for child in (node.left, node.right):  # pushed left first, so right pops first
                if child is not None:
                    stack.append((child, depth + 1))
        return view
