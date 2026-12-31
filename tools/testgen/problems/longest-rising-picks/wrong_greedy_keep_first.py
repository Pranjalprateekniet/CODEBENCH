class Solution:
    def longest_rising(self, prices):
        # Greedy: always pick an item if it beats the last pick.
        count, last = 0, None
        for p in prices:
            if last is None or p > last:
                count, last = count + 1, p
        return count
