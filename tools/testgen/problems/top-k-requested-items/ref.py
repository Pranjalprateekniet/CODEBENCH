class Solution:
    def top_requested(self, requests: list[int], k: int) -> list[int]:
        counts = {}
        for r in requests:
            counts[r] = counts.get(r, 0) + 1
        # Bucket by frequency: O(n), no sort of all values needed.
        buckets = [[] for _ in range(len(requests) + 1)]
        for value, c in counts.items():
            buckets[c].append(value)
        out = []
        for c in range(len(buckets) - 1, 0, -1):
            out.extend(buckets[c])
            if len(out) >= k:
                return out[:k]
        return out
