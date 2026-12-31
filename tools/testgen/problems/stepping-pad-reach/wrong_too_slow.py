class Solution:
    def can_reach_end(self, pads):
        # Naive: mark every pad each reachable pad can hop to, O(n * hop length).
        n = len(pads)
        ok = [False] * n
        ok[0] = True
        for i in range(n):
            if ok[i]:
                for j in range(i + 1, min(n, i + pads[i] + 1)):
                    ok[j] = True
        return ok[-1]
