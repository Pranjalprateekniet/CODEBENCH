class Solution:
    def best_streak(self, profits):
        return max(sum(profits[i:j]) for i in range(len(profits)) for j in range(i + 1, len(profits) + 1))
