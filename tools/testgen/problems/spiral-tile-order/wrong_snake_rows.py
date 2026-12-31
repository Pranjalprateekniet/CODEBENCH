class Solution:
    def spiral_order(self, matrix):
        # Boustrophedon: left-to-right, then right-to-left on the next row.
        out = []
        for i, row in enumerate(matrix):
            out.extend(row if i % 2 == 0 else row[::-1])
        return out
