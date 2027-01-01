class Solution:
    def mould_minutes(self, grid):
        # Naive: rescan the whole grid every minute, O(minutes * cells).
        state = [row[:] for row in grid]
        rows, cols, minutes = len(state), len(state[0]), 0
        while True:
            turn = []
            fresh = False
            for r in range(rows):
                for c in range(cols):
                    if state[r][c] == 1:
                        fresh = True
                        if ((r > 0 and state[r - 1][c] == 2) or (r + 1 < rows and state[r + 1][c] == 2)
                                or (c > 0 and state[r][c - 1] == 2) or (c + 1 < cols and state[r][c + 1] == 2)):
                            turn.append((r, c))
            if not fresh:
                return minutes
            if not turn:
                return -1
            for r, c in turn:
                state[r][c] = 2
            minutes += 1
