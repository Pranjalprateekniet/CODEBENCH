class Solution:
    def best_rental(self, footfall: list[int]) -> int:
        take = skip = 0  # best totals with / without renting the previous stall
        for f in footfall:
            take, skip = skip + f, max(skip, take)
        return max(take, skip)
