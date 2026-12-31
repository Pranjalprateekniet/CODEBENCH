class Solution:
    def can_split_evenly(self, crates):
        # Assumes any even total can be split.
        return sum(crates) % 2 == 0
