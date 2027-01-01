class Solution:
    def best_rental(self, footfall):
        # Only compares "every even stall" with "every odd stall".
        return max(sum(footfall[0::2]), sum(footfall[1::2]))
