from collections import Counter


class Solution:
    def same_tiles(self, s, t):
        # Only checks that t can be spelled from s's tiles; leftover tiles are ignored.
        have = Counter(s)
        return all(have[ch] >= n for ch, n in Counter(t).items())
