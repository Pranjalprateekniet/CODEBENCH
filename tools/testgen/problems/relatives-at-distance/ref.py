class Solution:
    def at_distance(self, root: "TreeNode | None", target: int, k: int) -> list[int]:
        # Treat the tree as an undirected graph (child and parent links), then BFS.
        adj, stack, start = {root: []}, [root], None
        while stack:
            node = stack.pop()
            if node.val == target:
                start = node
            for child in (node.left, node.right):
                if child is not None:
                    adj[node].append(child)
                    adj[child] = [node]
                    stack.append(child)
        frontier, seen = [start], {start}
        for _ in range(k):
            nxt = []
            for node in frontier:
                for other in adj[node]:
                    if other not in seen:
                        seen.add(other)
                        nxt.append(other)
            frontier = nxt
        return [node.val for node in frontier]
