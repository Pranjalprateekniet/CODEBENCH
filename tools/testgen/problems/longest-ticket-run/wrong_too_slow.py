class Solution:
    def longest_run(self, tickets):
        # Naive: walk upward from every number, not only from the start of a run, O(n^2).
        values, best = set(tickets), 0
        for v in tickets:
            end = v
            while end + 1 in values:
                end += 1
            best = max(best, end - v + 1)
        return best
