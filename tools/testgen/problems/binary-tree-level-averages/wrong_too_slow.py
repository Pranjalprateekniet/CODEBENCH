class Solution:
    def level_averages(self, root):
        # Naive: one full traversal per depth, O(n * height).
        out, depth = [], 0
        while True:
            total, count, stack = 0, 0, [(root, 0)]
            while stack:
                node, d = stack.pop()
                if node is None or d > depth:
                    continue
                if d == depth:
                    total += node.val
                    count += 1
                stack.append((node.left, d + 1))
                stack.append((node.right, d + 1))
            if count == 0:
                return out
            out.append(total / count)
            depth += 1
