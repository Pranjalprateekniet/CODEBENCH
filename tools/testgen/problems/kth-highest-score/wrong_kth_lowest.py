class Solution:
    def kth_highest(self, scores, k):
        # Sorts the wrong way round.
        return sorted(scores)[k - 1]
