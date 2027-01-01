class Solution:
    def is_mirror_canopy(self, root):
        # Checks that each level's codes read the same both ways, ignoring missing
        # children, so lopsided shapes pass.
        level = [root]
        while level:
            vals = [n.val for n in level]
            if vals != vals[::-1]:
                return False
            level = [c for n in level for c in (n.left, n.right) if c is not None]
        return True
