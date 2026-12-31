class Solution:
    def can_reach_end(self, pads: list[int]) -> bool:
        reach = 0
        for i, hop in enumerate(pads):
            if i > reach:
                return False
            reach = max(reach, i + hop)
        return True
