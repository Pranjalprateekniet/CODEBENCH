class Solution:
    def others_product(self, tiles):
        # Naive: multiply all the other tiles for every position, O(n^2).
        out = []
        for i in range(len(tiles)):
            p = 1
            for j in range(len(tiles)):
                if j != i:
                    p *= tiles[j]
            out.append(p)
        return out
