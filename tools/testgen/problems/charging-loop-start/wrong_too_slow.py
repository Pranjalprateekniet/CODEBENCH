class Solution:
    def loop_start(self, charge, drain):
        # Naive: simulate a full loop from every stop, O(n^2).
        n = len(charge)
        for s in range(n):
            tank, ok = 0, True
            for k in range(n):
                i = (s + k) % n
                tank += charge[i] - drain[i]
                if tank < 0:
                    ok = False
                    break
            if ok:
                return s
        return -1
