class Solution:
    def tablet_value(self, s):
        # Knows IV and IX, but reads XL, XC, CD and CM by adding.
        worth = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
        total = sum(worth[ch] for ch in s)
        return total - 2 * (s.count("IV") + s.count("IX"))
