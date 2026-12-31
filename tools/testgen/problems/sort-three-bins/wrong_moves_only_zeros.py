class Solution:
    def sort_bins(self, items):
        # Pushes the 0s to the front but leaves 1s and 2s in their original order.
        zeros = [v for v in items if v == 0]
        return zeros + [v for v in items if v != 0]
