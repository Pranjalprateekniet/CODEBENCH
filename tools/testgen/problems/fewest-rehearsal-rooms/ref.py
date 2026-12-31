class Solution:
    def fewest_rooms(self, bookings: list[list[int]]) -> int:
        # Sweep: at equal times, ends (-1) come before starts (+1), so a freed room is reused.
        events = [(s, 1) for s, _ in bookings] + [(e, -1) for _, e in bookings]
        events.sort()
        rooms = best = 0
        for _, delta in events:
            rooms += delta
            best = max(best, rooms)
        return best
