class Solution:
    def can_split_evenly(self, crates):
        total, n = sum(crates), len(crates)
        return any(2 * sum(crates[i] for i in range(n) if mask >> i & 1) == total
                   for mask in range(1 << n))
