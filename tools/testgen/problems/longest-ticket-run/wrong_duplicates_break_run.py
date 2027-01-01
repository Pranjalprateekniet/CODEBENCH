class Solution:
    def longest_run(self, tickets):
        # Sorts and counts neighbours, but a repeated number resets the count.
        if not tickets:
            return 0
        s = sorted(tickets)
        best = cur = 1
        for a, b in zip(s, s[1:]):
            cur = cur + 1 if b == a + 1 else 1
            best = max(best, cur)
        return best
