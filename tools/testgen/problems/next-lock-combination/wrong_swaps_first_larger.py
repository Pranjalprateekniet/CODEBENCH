class Solution:
    def next_combination(self, dials):
        # Swaps with the first larger value after the pivot, not the smallest larger one.
        out = list(dials)
        i = len(out) - 2
        while i >= 0 and out[i] >= out[i + 1]:
            i -= 1
        if i >= 0:
            j = i + 1
            while out[j] <= out[i]:
                j += 1
            out[i], out[j] = out[j], out[i]
        out[i + 1:] = out[i + 1:][::-1]
        return out
