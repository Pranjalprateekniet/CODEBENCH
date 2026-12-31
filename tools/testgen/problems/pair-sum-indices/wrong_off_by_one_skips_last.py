class Solution:
    def pair_sum_indices(self, nums, target):
        seen = {}
        for i in range(len(nums) - 1):
            if target - nums[i] in seen:
                return [seen[target - nums[i]], i]
            seen[nums[i]] = i
        return []
