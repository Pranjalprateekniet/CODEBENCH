class Solution:
    def best_streak(self, profits):
        # Resets the running sum to 0 and starts best at 0: an all-loss array gives 0.
        best = cur = 0
        for p in profits:
            cur = max(0, cur + p)
            best = max(best, cur)
        return best
