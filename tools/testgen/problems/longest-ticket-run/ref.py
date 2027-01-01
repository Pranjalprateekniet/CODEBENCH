class Solution:
    def longest_run(self, tickets: list[int]) -> int:
        values = set(tickets)
        best = 0
        for v in values:
            if v - 1 not in values:  # only start counting at the bottom of a run
                end = v
                while end + 1 in values:
                    end += 1
                best = max(best, end - v + 1)
        return best
