class Solution:
    def sort_bins(self, items):
        # Naive: bubble sort, O(n^2).
        out = list(items)
        n = len(out)
        for end in range(n - 1, 0, -1):
            swapped = False
            for i in range(end):
                if out[i] > out[i + 1]:
                    out[i], out[i + 1] = out[i + 1], out[i]
                    swapped = True
            if not swapped:
                break
        return out
