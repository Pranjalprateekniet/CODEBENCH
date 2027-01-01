class Solution:
    def merge_reserved(self, first, m, second, n):
        # Treats the placeholder zeros as real tickets, then trims to m + n.
        return sorted(first + second)[:m + n]
