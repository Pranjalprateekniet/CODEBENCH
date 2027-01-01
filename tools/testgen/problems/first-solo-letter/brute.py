class Solution:
    def first_solo_index(self, s):
        for i, ch in enumerate(s):
            if s.count(ch) == 1:
                return i
        return -1
