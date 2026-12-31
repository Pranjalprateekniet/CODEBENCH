class Solution:
    def is_mirror_reading(self, x):
        return str(x) == str(x)[::-1]
