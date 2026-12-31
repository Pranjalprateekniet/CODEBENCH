class Solution:
    def count_readings(self, s: str) -> int:
        prev, cur = 1, 1 if s[0] != "0" else 0
        for i in range(1, len(s)):
            nxt = cur if s[i] != "0" else 0
            two = int(s[i - 1:i + 1])
            if s[i - 1] != "0" and two <= 26:
                nxt += prev
            prev, cur = cur, nxt
        return cur
