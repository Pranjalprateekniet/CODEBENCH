class Solution:
    def common_trace_length(self, first, second):
        # Try every subset of the shorter string's positions, longest first.
        short, long_ = sorted((first, second), key=len)

        def is_trace(sub):
            it = iter(long_)
            return all(ch in it for ch in sub)

        best = 0
        for mask in range(1 << len(short)):
            sub = "".join(short[i] for i in range(len(short)) if mask >> i & 1)
            if len(sub) > best and is_trace(sub):
                best = len(sub)
        return best
