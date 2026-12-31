class Solution:
    def next_combination(self, dials: list[int]) -> list[int]:
        out = list(dials)
        i = len(out) - 2
        while i >= 0 and out[i] >= out[i + 1]:
            i -= 1
        if i >= 0:
            j = len(out) - 1
            while out[j] <= out[i]:
                j -= 1
            out[i], out[j] = out[j], out[i]
        out[i + 1:] = out[i + 1:][::-1]
        return out
