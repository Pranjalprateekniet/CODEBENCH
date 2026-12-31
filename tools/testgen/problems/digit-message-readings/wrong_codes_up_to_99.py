class Solution:
    def count_readings(self, s):
        # Accepts any two-digit code without a leading zero, not just 10..26.
        prev, cur = 1, 1 if s[0] != "0" else 0
        for i in range(1, len(s)):
            nxt = cur if s[i] != "0" else 0
            if s[i - 1] != "0":
                nxt += prev
            prev, cur = cur, nxt
        return cur
