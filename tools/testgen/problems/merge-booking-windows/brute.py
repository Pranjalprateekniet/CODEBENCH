class Solution:
    def merge_bookings(self, bookings):
        # Mark every half-step point each window covers (doubled coordinates), then read
        # off the runs: windows sharing an instant share a point, [2, 4] and [5, 10] do not.
        covered = set()
        for start, end in bookings:
            covered.update(range(2 * start, 2 * end + 1))
        runs = []
        for t in sorted(covered):
            if runs and t == runs[-1] + 1:
                runs[-1] = t
            else:
                runs.extend([t, t])
        return [t // 2 for t in runs]
