class Solution:
    def next_combination(self, dials):
        # Naive: from the right, scan everything after each position for the smallest
        # larger value, O(n^2) on a descending arrangement.
        out = list(dials)
        for i in range(len(out) - 2, -1, -1):
            best = -1
            for j in range(i + 1, len(out)):
                if out[j] > out[i] and (best == -1 or out[j] <= out[best]):
                    best = j
            if best != -1:
                out[i], out[best] = out[best], out[i]
                out[i + 1:] = sorted(out[i + 1:])
                return out
        return sorted(out)
