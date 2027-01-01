class Solution:
    def common_trace_length(self, first: str, second: str) -> int:
        prev = [0] * (len(second) + 1)
        for a in first:
            cur = [0]
            for j, b in enumerate(second):
                cur.append(prev[j] + 1 if a == b else max(prev[j + 1], cur[j]))
            prev = cur
        return prev[-1]
