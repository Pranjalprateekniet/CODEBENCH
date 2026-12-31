class Solution:
    def tablet_value(self, s):
        # Write out every number from 1 to 3999 and find the one that matches.
        pairs = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                 (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
        for value in range(1, 4000):
            rest, text = value, ""
            for worth, symbols in pairs:
                while rest >= worth:
                    text += symbols
                    rest -= worth
            if text == s:
                return value
        return 0
