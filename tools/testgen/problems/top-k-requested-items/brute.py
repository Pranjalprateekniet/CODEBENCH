class Solution:
    def top_requested(self, requests, k):
        values = sorted(set(requests), key=lambda v: -requests.count(v))
        return values[:k]
