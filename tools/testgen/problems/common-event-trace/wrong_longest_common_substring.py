class Solution:
    def common_trace_length(self, first, second):
        # Longest common contiguous run instead of an in-order trace.
        best = 0
        prev = [0] * (len(second) + 1)
        for a in first:
            cur = [0]
            for j, b in enumerate(second):
                cur.append(prev[j] + 1 if a == b else 0)
            best = max(best, max(cur))
            prev = cur
        return best
