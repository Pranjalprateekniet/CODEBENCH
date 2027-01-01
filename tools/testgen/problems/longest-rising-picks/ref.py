from bisect import bisect_left


class Solution:
    def longest_rising(self, prices: list[int]) -> int:
        tails = []  # tails[k] = smallest last price of a rising pick of length k + 1
        for p in prices:
            i = bisect_left(tails, p)
            if i == len(tails):
                tails.append(p)
            else:
                tails[i] = p
        return len(tails)
