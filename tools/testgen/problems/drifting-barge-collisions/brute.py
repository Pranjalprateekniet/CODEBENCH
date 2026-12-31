class Solution:
    def surviving_barges(self, barges):
        # Resolve the first meeting pair (east then west) until none is left.
        row = list(barges)
        while True:
            for i in range(len(row) - 1):
                if row[i] > 0 > row[i + 1]:
                    a, b = row[i], -row[i + 1]
                    row[i:i + 2] = [] if a == b else ([row[i]] if a > b else [row[i + 1]])
                    break
            else:
                return row
