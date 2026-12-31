class Solution:
    def tablet_value(self, s):
        # On a subtractive pair, subtracts the smaller symbol once but has already added it.
        worth = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
        total, prev = 0, 0
        for ch in s:
            cur = worth[ch]
            total += cur - prev if prev < cur else cur
            prev = cur
        return total
