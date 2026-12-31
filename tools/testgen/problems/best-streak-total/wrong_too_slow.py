class Solution:
    def best_streak(self, profits):
        # Naive: every start day, extend to every end day, O(n^2).
        best = profits[0]
        for i in range(len(profits)):
            total = 0
            for j in range(i, len(profits)):
                total += profits[j]
                if total > best:
                    best = total
        return best
