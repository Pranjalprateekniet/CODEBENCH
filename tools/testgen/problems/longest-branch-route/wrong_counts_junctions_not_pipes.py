class Solution:
    def longest_route(self, root):
        # Correct search, but counts junctions on the route instead of pipes.
        height, best = {None: 0}, 0
        stack = [(root, False)]
        while stack:
            node, done = stack.pop()
            if node is None:
                continue
            if done:
                lh, rh = height[node.left], height[node.right]
                best = max(best, lh + rh + 1)
                height[node] = 1 + max(lh, rh)
            else:
                stack.extend([(node, True), (node.left, False), (node.right, False)])
        return best
