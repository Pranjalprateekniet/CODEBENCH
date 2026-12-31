class Solution:
    def count_target_runs(self, changes, k):
        # Prefix-sum counting without the empty prefix, so runs starting on day 0 are lost.
        seen = {}
        total = count = 0
        for c in changes:
            total += c
            count += seen.get(total - k, 0)
            seen[total] = seen.get(total, 0) + 1
        return count
