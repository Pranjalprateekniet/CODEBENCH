class Solution:
    def count_target_runs(self, changes, k):
        n = len(changes)
        return sum(1 for i in range(n) for j in range(i + 1, n + 1) if sum(changes[i:j]) == k)
