class Solution:
    def can_split_evenly(self, crates):
        # Naive: put each crate on either truck, recursively, exponential.
        total = sum(crates)
        if total % 2:
            return False

        def fits(i, left):
            if left == 0:
                return True
            if i == len(crates) or left < 0:
                return False
            return fits(i + 1, left - crates[i]) or fits(i + 1, left)
        return fits(0, total // 2)
