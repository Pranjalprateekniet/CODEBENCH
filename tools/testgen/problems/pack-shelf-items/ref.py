class Solution:
    def pack_shelf(self, slots: list[int]) -> list[int]:
        out = list(slots)
        write = 0
        for value in slots:
            if value != 0:
                out[write] = value
                write += 1
        for i in range(write, len(out)):
            out[i] = 0
        return out
