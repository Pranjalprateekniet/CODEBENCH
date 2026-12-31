class Solution:
    def others_product(self, tiles):
        out = []
        for i in range(len(tiles)):
            p = 1
            for j, t in enumerate(tiles):
                if j != i:
                    p *= t
            out.append(p)
        return out
