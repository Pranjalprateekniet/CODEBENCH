from itertools import combinations


class Solution:
    def can_plant(self, plots, n):
        # Try every set of n empty plots.
        empty = [i for i, v in enumerate(plots) if v == 0]
        for chosen in combinations(empty, n):
            row = list(plots)
            for i in chosen:
                row[i] = 1
            if all(not (a and b) for a, b in zip(row, row[1:])):
                return True
        return False
