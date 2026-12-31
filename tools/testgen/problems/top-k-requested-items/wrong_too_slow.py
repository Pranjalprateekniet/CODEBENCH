class Solution:
    def top_requested(self, requests, k):
        # Naive: count each distinct number with a full pass, O(n * distinct).
        counts = {}
        for v in set(requests):
            c = 0
            for r in requests:
                if r == v:
                    c += 1
            counts[v] = c
        return sorted(counts, key=lambda v: -counts[v])[:k]
