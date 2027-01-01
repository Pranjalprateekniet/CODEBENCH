class Solution:
    def tablet_value(self, s: str) -> int:
        worth = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
        total = 0
        for i, ch in enumerate(s):
            if i + 1 < len(s) and worth[ch] < worth[s[i + 1]]:
                total -= worth[ch]
            else:
                total += worth[ch]
        return total
