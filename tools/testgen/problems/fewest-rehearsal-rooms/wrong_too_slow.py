class Solution:
    def fewest_rooms(self, bookings):
        # Naive: for each booking's start, count every booking in progress, O(n^2).
        best = 0
        for t, _ in bookings:
            busy = 0
            for s, e in bookings:
                if s <= t < e:
                    busy += 1
            best = max(best, busy)
        return best
