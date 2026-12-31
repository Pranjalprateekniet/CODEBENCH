class Solution:
    def spiral_order(self, matrix):
        # Always walks all four sides, so a final single row or column is read twice.
        out = []
        top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1
        while top <= bottom and left <= right:
            out.extend(matrix[top][c] for c in range(left, right + 1))
            out.extend(matrix[r][right] for r in range(top + 1, bottom + 1))
            out.extend(matrix[bottom][c] for c in range(right - 1, left - 1, -1))
            out.extend(matrix[r][left] for r in range(bottom - 1, top, -1))
            top, bottom, left, right = top + 1, bottom - 1, left + 1, right - 1
        return out
