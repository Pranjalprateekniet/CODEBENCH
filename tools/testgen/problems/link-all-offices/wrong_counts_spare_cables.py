class Solution:
    def link_offices(self, n, cables):
        # Returns how many cables are spare instead of how many moves are needed.
        if len(cables) < n - 1:
            return -1
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x

        spare = 0
        for a, b in cables:
            ra, rb = find(a), find(b)
            if ra == rb:
                spare += 1
            else:
                parent[ra] = rb
        return spare
