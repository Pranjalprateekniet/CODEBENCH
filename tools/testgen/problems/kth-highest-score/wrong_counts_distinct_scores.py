class Solution:
    def kth_highest(self, scores, k):
        # Removes duplicates first, so tied scores share one position.
        distinct = sorted(set(scores), reverse=True)
        return distinct[min(k, len(distinct)) - 1]
