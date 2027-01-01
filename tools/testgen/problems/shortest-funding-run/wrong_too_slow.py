class Solution:
    def shortest_run(self, target, donations):
        # Naive: from every start day, extend until the target is reached, O(n^2).
        n, best = len(donations), len(donations) + 1
        for i in range(n):
            total = 0
            for j in range(i, n):
                total += donations[j]
                if total >= target:
                    best = min(best, j - i + 1)
                    break
        return 0 if best > n else best
