class Solution:
    def cave_depth(self, root):
        # Only ever follows left branches.
        depth, node = 0, root
        while node is not None:
            depth += 1
            node = node.left
        return depth
