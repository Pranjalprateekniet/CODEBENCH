class Solution:
    def loop_start(self, charge, drain):
        # Starts where charge minus drain is largest, if the loop balances at all.
        if sum(charge) < sum(drain):
            return -1
        return max(range(len(charge)), key=lambda i: charge[i] - drain[i])
