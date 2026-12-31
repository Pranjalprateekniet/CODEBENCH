class Solution:
    def best_streak(self, profits: list[int]) -> int:
        best = cur = profits[0]
        for p in profits[1:]:
            cur = max(p, cur + p)
            best = max(best, cur)
        return best
