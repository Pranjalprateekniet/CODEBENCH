class Solution:
    def east_view(self, root: "TreeNode | None") -> list[int]:
        view, level = [], [root] if root is not None else []
        while level:
            view.append(level[-1].val)
            level = [c for node in level for c in (node.left, node.right) if c is not None]
        return view
