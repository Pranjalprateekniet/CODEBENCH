class Solution:
    def loop_start(self, charge: list[int], drain: list[int]) -> int:
        total = tank = start = 0
        for i in range(len(charge)):
            diff = charge[i] - drain[i]
            total += diff
            tank += diff
            if tank < 0:  # no start up to i works: try the next stop
                start, tank = i + 1, 0
        return start if total >= 0 else -1
