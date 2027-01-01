class Solution:
    def collapse_twins(self, s):
        # Delete the first matching pair, again and again, straight from the definition.
        while True:
            for i in range(len(s) - 1):
                if s[i] == s[i + 1]:
                    s = s[:i] + s[i + 2:]
                    break
            else:
                return s
