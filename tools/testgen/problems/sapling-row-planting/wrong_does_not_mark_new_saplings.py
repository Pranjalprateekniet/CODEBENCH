class Solution:
    def can_plant(self, plots, n):
        # Counts every empty plot with empty neighbours, but never records the new
        # saplings, so neighbouring plots are both counted.
        count = 0
        for i, v in enumerate(plots):
            left = i == 0 or plots[i - 1] == 0
            right = i == len(plots) - 1 or plots[i + 1] == 0
            if v == 0 and left and right:
                count += 1
        return count >= n
