class Solution:
    def is_mirror_canopy(self, root):
        # Looks only at the root's two children.
        a, b = root.left, root.right
        if a is None or b is None:
            return a is b
        return a.val == b.val
