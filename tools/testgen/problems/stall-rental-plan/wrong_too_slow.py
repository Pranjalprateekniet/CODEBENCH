class Solution:
    def best_rental(self, footfall):
        # Naive: rent or skip each stall recursively, no memo, exponential.
        def best(i):
            if i >= len(footfall):
                return 0
            return max(footfall[i] + best(i + 2), best(i + 1))
        return best(0)
