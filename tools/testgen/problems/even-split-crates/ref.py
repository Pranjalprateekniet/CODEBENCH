class Solution:
    def can_split_evenly(self, crates: list[int]) -> bool:
        total = sum(crates)
        if total % 2:
            return False
        half = total // 2
        reachable = 1  # bit s is set when some subset sums to s
        for c in crates:
            reachable |= reachable << c
        return bool(reachable >> half & 1)
