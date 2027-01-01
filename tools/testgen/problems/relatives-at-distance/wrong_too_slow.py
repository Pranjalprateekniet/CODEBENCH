class Solution:
    def at_distance(self, root, target, k):
        # Naive: for every node, run a separate search for the target, O(n^2).
        adj, stack = {root: []}, [root]
        while stack:
            node = stack.pop()
            for child in (node.left, node.right):
                if child is not None:
                    adj[node].append(child)
                    adj[child] = [node]
                    stack.append(child)
        out = []
        for source in adj:
            dist, frontier, d = {source}, [source], 0
            while frontier and all(n.val != target for n in frontier):
                frontier = [o for n in frontier for o in adj[n] if o not in dist]
                dist.update(frontier)
                d += 1
            if d == k:
                out.append(source.val)
        return out
