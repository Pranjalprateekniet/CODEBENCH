from bisect import bisect_right


class Solution:
    def longest_rising(self, prices):
        # bisect_right lets equal prices extend the pick (non-decreasing, not rising).
        tails = []
        for p in prices:
            i = bisect_right(tails, p)
            if i == len(tails):
                tails.append(p)
            else:
                tails[i] = p
        return len(tails)
