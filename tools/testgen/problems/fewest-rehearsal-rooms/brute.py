class Solution:
    def fewest_rooms(self, bookings):
        # The answer is the most bookings in progress at any start time.
        return max(sum(1 for s, e in bookings if s <= t < e) for t, _ in bookings)
