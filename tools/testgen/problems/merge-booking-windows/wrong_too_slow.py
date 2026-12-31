class Solution:
    def merge_bookings(self, bookings):
        # Naive: insert windows one by one, scanning every merged window each time, O(n^2).
        merged = []
        for start, end in bookings:
            keep = []
            for a, b in merged:
                if b < start or a > end:
                    keep.append([a, b])
                else:
                    start, end = min(start, a), max(end, b)
            keep.append([start, end])
            merged = keep
        merged.sort()
        return [x for w in merged for x in w]
