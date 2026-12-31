class Solution:
    def loop_start(self, charge, drain):
        n = len(charge)
        for s in range(n):
            tank = 0
            for k in range(n):
                i = (s + k) % n
                tank += charge[i] - drain[i]
                if tank < 0:
                    break
            else:
                return s
        return -1
