class Solution:
    def count_readings(self, s):
        # Treats "0" as readable on its own and ignores leading-zero codes.
        prev, cur = 1, 1
        for i in range(1, len(s)):
            nxt = cur
            if int(s[i - 1:i + 1]) <= 26:
                nxt += prev
            prev, cur = cur, nxt
        return cur
