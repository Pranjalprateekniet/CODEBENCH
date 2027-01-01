class Solution:
    def longest_route(self, root: "TreeNode | None") -> int:
        # Iterative post-order: height of each node from its children's heights.
        height, best = {None: 0}, 0
        stack = [(root, False)]
        while stack:
            node, done = stack.pop()
            if node is None:
                continue
            if done:
                lh, rh = height[node.left], height[node.right]
                best = max(best, lh + rh)
                height[node] = 1 + max(lh, rh)
            else:
                stack.extend([(node, True), (node.left, False), (node.right, False)])
        return best
