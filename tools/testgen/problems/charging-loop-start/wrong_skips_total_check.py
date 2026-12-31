class Solution:
    def loop_start(self, charge, drain):
        # Finds the candidate start but never checks that the whole loop balances.
        tank = start = 0
        for i in range(len(charge)):
            tank += charge[i] - drain[i]
            if tank < 0:
                start, tank = i + 1, 0
        return start if start < len(charge) else -1
