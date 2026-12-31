class Solution:
    def top_requested(self, requests, k):
        # Returns the first k different numbers in the log.
        return list(dict.fromkeys(requests))[:k]
