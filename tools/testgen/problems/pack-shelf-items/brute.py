class Solution:
    def pack_shelf(self, slots):
        items = [v for v in slots if v != 0]
        return items + [0] * (len(slots) - len(items))
