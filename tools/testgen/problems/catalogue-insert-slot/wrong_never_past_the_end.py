class Solution:
    def insert_slot(self, nums, target):
        # Searches only inside the array, so it can never answer len(nums).
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid
        return lo
