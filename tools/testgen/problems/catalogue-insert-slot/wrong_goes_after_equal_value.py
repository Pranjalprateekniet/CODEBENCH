class Solution:
    def insert_slot(self, nums, target):
        # Upper bound instead of lower bound: a present target lands one slot too far.
        lo, hi = 0, len(nums)
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] <= target:
                lo = mid + 1
            else:
                hi = mid
        return lo
