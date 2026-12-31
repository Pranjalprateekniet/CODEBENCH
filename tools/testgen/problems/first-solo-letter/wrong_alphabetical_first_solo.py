from collections import Counter


class Solution:
    def first_solo_index(self, s):
        # Looks for solo letters in alphabet order instead of string order.
        counts = Counter(s)
        for ch in "abcdefghijklmnopqrstuvwxyz":
            if counts[ch] == 1:
                return s.index(ch)
        return -1
