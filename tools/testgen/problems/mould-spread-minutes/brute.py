class Solution:
    def mould_minutes(self, grid):
        # Simulate minute by minute from the definition.
        state = [row[:] for row in grid]
        rows, cols, minutes = len(state), len(state[0]), 0
        while any(1 in row for row in state):
            turn = [(r, c) for r in range(rows) for c in range(cols) if state[r][c] == 1 and any(
                0 <= y < rows and 0 <= x < cols and state[y][x] == 2
                for y, x in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)))]
            if not turn:
                return -1
            for r, c in turn:
                state[r][c] = 2
            minutes += 1
        return minutes
