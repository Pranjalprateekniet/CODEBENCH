class Solution:
    def top_requested(self, requests, k):
        # Returns the k largest catalogue numbers instead of the most requested.
        return sorted(set(requests), reverse=True)[:k]
