class Solution:
    def shortest_run(self, target, donations):
        # Shrinks the window by at most one day per new day ("if" instead of "while").
        best, total, lo = len(donations) + 1, 0, 0
        for hi, d in enumerate(donations):
            total += d
            if total >= target:
                best = min(best, hi - lo + 1)
                total -= donations[lo]
                lo += 1
        return 0 if best > len(donations) else best
