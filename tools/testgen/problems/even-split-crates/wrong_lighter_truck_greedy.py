class Solution:
    def can_split_evenly(self, crates):
        # Greedy: heaviest crates first, each onto the currently lighter truck.
        a = b = 0
        for c in sorted(crates, reverse=True):
            if a <= b:
                a += c
            else:
                b += c
        return a == b
