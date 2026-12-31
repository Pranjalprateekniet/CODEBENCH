class Solution:
    def shortest_run(self, target, donations):
        # Requires the total to exceed the target, not just reach it.
        best, total, lo = len(donations) + 1, 0, 0
        for hi, d in enumerate(donations):
            total += d
            while total > target:
                best = min(best, hi - lo + 1)
                total -= donations[lo]
                lo += 1
        return 0 if best > len(donations) else best
