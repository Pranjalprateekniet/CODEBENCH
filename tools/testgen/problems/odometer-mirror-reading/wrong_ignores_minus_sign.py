class Solution:
    def is_mirror_reading(self, x):
        digits = str(abs(x))
        return digits == digits[::-1]
