class Solution:
    def longest_run(self, tickets):
        # Only counts runs that are already next to each other in the drum.
        if not tickets:
            return 0
        best = cur = 1
        for a, b in zip(tickets, tickets[1:]):
            cur = cur + 1 if b == a + 1 else 1
            best = max(best, cur)
        return best
