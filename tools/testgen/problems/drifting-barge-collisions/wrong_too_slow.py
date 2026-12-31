class Solution:
    def surviving_barges(self, barges):
        # Naive: rescan the whole row for a meeting pair after every sinking, O(n^2).
        row = list(barges)
        i = 0
        while i < len(row) - 1:
            if row[i] > 0 > row[i + 1]:
                a, b = row[i], -row[i + 1]
                row[i:i + 2] = [] if a == b else ([row[i]] if a > b else [row[i + 1]])
                i = 0
            else:
                i += 1
        return row
