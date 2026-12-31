class Solution:
    def merge_reserved(self, first: list[int], m: int, second: list[int], n: int) -> list[int]:
        out = list(first)
        i, j, k = m - 1, n - 1, m + n - 1
        while j >= 0:
            if i >= 0 and out[i] > second[j]:
                out[k] = out[i]
                i -= 1
            else:
                out[k] = second[j]
                j -= 1
            k -= 1
        return out
