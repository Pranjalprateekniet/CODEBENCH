from collections import deque
class Solution:
    def level_averages(self, root):
        out, q = [], deque([root])
        while q:
            n, total = len(q), 0
            for _ in range(n):
                node = q.popleft()
                total += node.val
                if node.left: q.append(node.left)
                if node.right: q.append(node.right)
            out.append(float(total // n))
        return out
