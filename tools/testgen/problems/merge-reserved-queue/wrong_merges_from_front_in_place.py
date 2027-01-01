class Solution:
    def merge_reserved(self, first, m, second, n):
        # Writes from the front of first, overwriting real tickets before reading them.
        out = list(first)
        i = j = k = 0
        while j < n:
            if i < m and out[i] <= second[j]:
                out[k] = out[i]
                i += 1
            else:
                out[k] = second[j]
                j += 1
            k += 1
        return out
