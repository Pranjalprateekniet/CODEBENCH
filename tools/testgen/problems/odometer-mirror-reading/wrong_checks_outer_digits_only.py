class Solution:
    def is_mirror_reading(self, x):
        digits = str(x)
        return digits[0] == digits[-1]
