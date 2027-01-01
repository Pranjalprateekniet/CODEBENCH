class Solution:
    def longest_mirror(self, s):
        # Every substring, longest first, earliest first.
        n = len(s)
        for length in range(n, 0, -1):
            for start in range(n - length + 1):
                sub = s[start:start + length]
                if sub == sub[::-1]:
                    return sub
        return ""
