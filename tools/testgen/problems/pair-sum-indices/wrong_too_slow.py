class Solution:
    def pair_sum_indices(self, nums, target):
        # Naive: try every pair, O(n^2).
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    return [i, j]
        return []
