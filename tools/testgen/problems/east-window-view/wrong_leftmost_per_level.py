class Solution:
    def east_view(self, root):
        # Takes the first node of each level: the view from the west.
        view, level = [], [root] if root is not None else []
        while level:
            view.append(level[0].val)
            level = [c for n in level for c in (n.left, n.right) if c is not None]
        return view
