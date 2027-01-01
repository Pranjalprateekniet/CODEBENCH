class Solution:
    def longest_mirror(self, s):
        # Longest common substring of s and reversed s, which need not be a palindrome.
        r = s[::-1]
        best_len, best_end = 0, 0
        prev = [0] * (len(s) + 1)
        for i in range(1, len(s) + 1):
            cur = [0] * (len(s) + 1)
            for j in range(1, len(s) + 1):
                if s[i - 1] == r[j - 1]:
                    cur[j] = prev[j - 1] + 1
                    if cur[j] > best_len:
                        best_len, best_end = cur[j], i
            prev = cur
        return s[best_end - best_len:best_end]
