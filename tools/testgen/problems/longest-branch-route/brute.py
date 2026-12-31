class Solution:
    def longest_route(self, root):
        # Build the tree as an undirected graph, then BFS from every node.
        adj, stack = {root: []}, [root]
        while stack:
            node = stack.pop()
            for child in (node.left, node.right):
                if child is not None:
                    adj[node].append(child)
                    adj[child] = [node]
                    stack.append(child)
        best = 0
        for start in adj:
            dist, frontier = {start: 0}, [start]
            while frontier:
                nxt = []
                for u in frontier:
                    for v in adj[u]:
                        if v not in dist:
                            dist[v] = dist[u] + 1
                            nxt.append(v)
                frontier = nxt
            best = max(best, max(dist.values()))
        return best
