class Solution:
    def count_land_masses(self, grid):
        # Union-find over land cells: a different method from the reference's flood fill.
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
        return len({find(a) for a in parent})
