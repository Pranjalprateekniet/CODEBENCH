class Solution:
    def count_target_runs(self, changes, k):
        # Naive: every start day, extend to every end day, O(n^2).
        count, n = 0, len(changes)
        for i in range(n):
            total = 0
            for j in range(i, n):
                total += changes[j]
                if total == k:
                    count += 1
        return count
