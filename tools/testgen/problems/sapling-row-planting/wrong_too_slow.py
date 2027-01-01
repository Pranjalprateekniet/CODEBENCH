class Solution:
    def can_plant(self, plots, n):
        # Naive: plant one sapling at a time, rescanning the row from the start for a
        # free plot each time. O(len * n).
        row = list(plots)
        for _ in range(n):
            for i in range(len(row)):
                left = i == 0 or row[i - 1] == 0
                right = i == len(row) - 1 or row[i + 1] == 0
                if row[i] == 0 and left and right:
                    row[i] = 1
                    break
            else:
                return False
        return True
