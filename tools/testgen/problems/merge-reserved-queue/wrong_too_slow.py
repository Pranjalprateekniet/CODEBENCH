class Solution:
    def merge_reserved(self, first, m, second, n):
        # Naive: insert each ticket of second by shifting first's tail one step at a
        # time, O(m * n).
        out = list(first)
        size = m
        for value in second:
            pos = size
            while pos > 0 and out[pos - 1] > value:
                out[pos] = out[pos - 1]
                pos -= 1
            out[pos] = value
            size += 1
        return out
