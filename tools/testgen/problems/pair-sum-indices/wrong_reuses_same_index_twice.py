class Solution:
    def pair_sum_indices(self, nums, target):
        idx = {x: i for i, x in enumerate(nums)}
        for i, x in enumerate(nums):
            if target - x in idx:
                return [i, idx[target - x]]
        return []
