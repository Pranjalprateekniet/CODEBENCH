class Solution:
    def longest_open(self, fronts, k):
        # Adds k to the longest open run, assuming the shutters sit right next to it.
        best = cur = 0
        for v in fronts:
            cur = cur + 1 if v else 0
            best = max(best, cur)
        return min(len(fronts), best + k)
