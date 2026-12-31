class Solution:
    def kth_highest(self, scores, k):
        return sorted(scores, reverse=True)[k - 1]
