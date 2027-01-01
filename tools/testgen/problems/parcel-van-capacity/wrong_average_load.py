class Solution:
    def min_capacity(self, weights, days):
        # Average load per day, at least the heaviest parcel: ignores the order.
        return max(max(weights), -(-sum(weights) // days))
