class Solution:
    def others_product(self, tiles):
        # Forgets the second pass: only multiplies the tiles to the left.
        out, left = [], 1
        for t in tiles:
            out.append(left)
            left *= t
        return out
