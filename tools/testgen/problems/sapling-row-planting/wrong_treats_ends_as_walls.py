class Solution:
    def can_plant(self, plots, n):
        # Requires an empty plot on both sides, so the two end plots can never be used.
        row, count = list(plots), 0
        for i in range(1, len(row) - 1):
            if row[i - 1] == row[i] == row[i + 1] == 0:
                row[i] = 1
                count += 1
        return count >= n
