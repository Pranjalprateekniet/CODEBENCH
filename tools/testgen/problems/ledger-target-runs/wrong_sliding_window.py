class Solution:
    def count_target_runs(self, changes, k):
        # Two pointers, which only works when every change is positive.
        count = total = lo = 0
        for hi, c in enumerate(changes):
            total += c
            while total > k and lo <= hi:
                total -= changes[lo]
                lo += 1
            if total == k:
                count += 1
        return count
