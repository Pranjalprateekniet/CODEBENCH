class Solution:
    def largest_land_mass(self, grid):
        # Union-find over land cells, then the biggest set.
        rows, cols = len(grid), len(grid[0])
        parent = {(r, c): (r, c) for r in range(rows) for c in range(cols) if grid[r][c] == 1}

        def find(a):
            while parent[a] != a:
                a = parent[a]
            return a

        for r, c in list(parent):
            for nb in ((r + 1, c), (r, c + 1)):
                if nb in parent:
                    parent[find(nb)] = find((r, c))
        sizes = {}
        for a in parent:
            root = find(a)
            sizes[root] = sizes.get(root, 0) + 1
        return max(sizes.values(), default=0)
