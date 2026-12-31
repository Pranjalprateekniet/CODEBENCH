class Solution:
    def fewest_rooms(self, bookings):
        # Assigns rooms in the order bookings are listed, without sorting by start.
        free_at = []
        for s, e in bookings:
            for i, t in enumerate(free_at):
                if t <= s:
                    free_at[i] = e
                    break
            else:
                free_at.append(e)
        return len(free_at)
