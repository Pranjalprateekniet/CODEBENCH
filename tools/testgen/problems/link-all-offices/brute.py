class Solution:
    def link_offices(self, n, cables):
        if len(cables) < n - 1:
            return -1
        adj = {i: [] for i in range(n)}
        for a, b in cables:
            adj[a].append(b)
            adj[b].append(a)
        seen, groups = set(), 0
        for s in range(n):
            if s not in seen:
                groups += 1
                stack = [s]
                seen.add(s)
                while stack:
                    u = stack.pop()
                    for v in adj[u]:
                        if v not in seen:
                            seen.add(v)
                            stack.append(v)
        return groups - 1
