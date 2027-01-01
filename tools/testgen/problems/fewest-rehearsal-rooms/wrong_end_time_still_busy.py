class Solution:
    def fewest_rooms(self, bookings):
        # Treats a room as busy at its end time too, so back-to-back bookings clash.
        events = [(s, 0) for s, _ in bookings] + [(e, 1) for _, e in bookings]
        events.sort()
        rooms = best = 0
        for _, kind in events:
            rooms += 1 if kind == 0 else -1
            best = max(best, rooms)
        return best
