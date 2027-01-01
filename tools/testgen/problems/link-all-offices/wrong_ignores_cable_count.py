class Solution:
    def link_offices(self, n, cables):
        # Counts the groups but never checks there are enough cables to join them.
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x

        groups = n
        for a, b in cables:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                groups -= 1
        return groups - 1
