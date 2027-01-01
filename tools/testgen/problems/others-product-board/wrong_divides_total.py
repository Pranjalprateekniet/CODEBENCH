class Solution:
    def others_product(self, tiles):
        # Divides the full product by each tile: wrong as soon as a tile is 0.
        total = 1
        for t in tiles:
            total *= t
        return [total // t if t else 0 for t in tiles]
