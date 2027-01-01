class Solution:
    def at_distance(self, root, target, k):
        # BFS over child and parent links without remembering visited nodes, so routes
        # that step back count too.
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
        frontier = {start}
        for _ in range(k):
            frontier = {o for n in frontier for o in adj[n]}
        return [n.val for n in frontier]
