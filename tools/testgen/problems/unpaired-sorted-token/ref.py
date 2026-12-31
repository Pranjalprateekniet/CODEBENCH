class Solution:
    def unpaired_token(self, tokens: list[int]) -> int:
        lo, hi = 0, len(tokens) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if mid % 2 == 1:
                mid -= 1  # compare each pair at its even start
            if tokens[mid] == tokens[mid + 1]:
                lo = mid + 2
            else:
                hi = mid
        return tokens[lo]
