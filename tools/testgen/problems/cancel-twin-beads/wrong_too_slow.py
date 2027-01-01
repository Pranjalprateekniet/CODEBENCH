class Solution:
    def collapse_twins(self, s):
        # Naive: rescan from the start for a matching pair after every deletion, O(n^2).
        chars = list(s)
        i = 0
        while i < len(chars) - 1:
            if chars[i] == chars[i + 1]:
                del chars[i:i + 2]
                i = 0
            else:
                i += 1
        return "".join(chars)
