class Solution:
    def longest_open(self, fronts, k):
        # Reopens the first k shuttered fronts, then reports the longest open run.
        row, left = list(fronts), k
        for i, v in enumerate(row):
            if v == 0 and left:
                row[i], left = 1, left - 1
        best = cur = 0
        for v in row:
            cur = cur + 1 if v else 0
            best = max(best, cur)
        return best
