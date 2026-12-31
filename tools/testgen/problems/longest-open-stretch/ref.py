class Solution:
    def longest_open(self, fronts: list[int], k: int) -> int:
        lo = zeros = best = 0
        for hi, v in enumerate(fronts):
            zeros += v == 0
            while zeros > k:
                zeros -= fronts[lo] == 0
                lo += 1
            best = max(best, hi - lo + 1)
        return best
