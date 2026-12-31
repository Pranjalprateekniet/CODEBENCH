class Solution:
    def merge_bookings(self, bookings):
        ordered = sorted(bookings)
        merged = [list(ordered[0])]
        for i in range(1, len(ordered)):
            start, end = ordered[i]
            if start <= ordered[i - 1][1]:  # previous window, not the merged one
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        return [x for w in merged for x in w]
