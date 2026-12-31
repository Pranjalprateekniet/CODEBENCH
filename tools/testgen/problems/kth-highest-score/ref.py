import heapq


class Solution:
    def kth_highest(self, scores: list[int], k: int) -> int:
        # Keep the k highest scores seen so far in a min-heap: O(n log k).
        heap = scores[:k]
        heapq.heapify(heap)
        for s in scores[k:]:
            if s > heap[0]:
                heapq.heapreplace(heap, s)
        return heap[0]
