class Solution:
    def min_pace(self, trees, hours):
        # Total fruit divided by hours: ignores that one hour cannot span two trees.
        return max(1, -(-sum(trees) // hours))
