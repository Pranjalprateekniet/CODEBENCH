class Solution:
    def spiral_order(self, matrix):
        # Walk with a direction vector, turning right at walls and visited tiles.
        m, n = len(matrix), len(matrix[0])
        seen = [[False] * n for _ in range(m)]
        out, r, c, d = [], 0, 0, 0
        moves = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        for _ in range(m * n):
            out.append(matrix[r][c])
            seen[r][c] = True
            nr, nc = r + moves[d][0], c + moves[d][1]
            if not (0 <= nr < m and 0 <= nc < n) or seen[nr][nc]:
                d = (d + 1) % 4
                nr, nc = r + moves[d][0], c + moves[d][1]
            r, c = nr, nc
        return out
