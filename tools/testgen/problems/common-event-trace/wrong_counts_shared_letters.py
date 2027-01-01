from collections import Counter


class Solution:
    def common_trace_length(self, first, second):
        # Ignores order: counts letters the two logs have in common.
        return sum((Counter(first) & Counter(second)).values())
