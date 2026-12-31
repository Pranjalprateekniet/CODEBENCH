class Solution:
    def is_mirror_reading(self, x):
        # The half-reversal trick without the "ends in 0" guard.
        if x < 0:
            return False
        back = 0
        while x > back:
            back = back * 10 + x % 10
            x //= 10
        return x == back or x == back // 10
