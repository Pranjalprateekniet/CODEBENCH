class Solution:
    def best_streak(self, profits):
        # Only considers runs that start on the first day (best prefix sum).
        best = total = profits[0]
        for p in profits[1:]:
            total += p
            best = max(best, total)
        return best
