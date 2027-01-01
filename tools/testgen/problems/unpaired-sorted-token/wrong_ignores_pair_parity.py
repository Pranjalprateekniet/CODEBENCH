class Solution:
    def unpaired_token(self, tokens):
        # Binary search that compares mid with mid + 1 without aligning mid to a pair.
        lo, hi = 0, len(tokens) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if tokens[mid] == tokens[mid + 1]:
                lo = mid + 2
            else:
                hi = mid
        return tokens[lo]
