class Solution:
    def shortest_run(self, target, donations):
        n = len(donations)
        for length in range(1, n + 1):
            for i in range(n - length + 1):
                if sum(donations[i:i + length]) >= target:
                    return length
        return 0
