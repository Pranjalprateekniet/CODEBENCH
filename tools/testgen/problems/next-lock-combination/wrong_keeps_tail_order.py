class Solution:
    def next_combination(self, dials):
        # Correct swap, but forgets to reverse the tail after it.
        out = list(dials)
        i = len(out) - 2
        while i >= 0 and out[i] >= out[i + 1]:
            i -= 1
        if i < 0:
            return out[::-1]
        j = len(out) - 1
        while out[j] <= out[i]:
            j -= 1
        out[i], out[j] = out[j], out[i]
        return out
