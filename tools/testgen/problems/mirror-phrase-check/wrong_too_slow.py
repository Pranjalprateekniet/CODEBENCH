class Solution:
    def is_mirror_phrase(self, s):
        # Naive: rebuilds the cleaned string on every comparison, O(n^2).
        i = 0
        while True:
            kept = "".join(c.lower() for c in s if c.isalnum())
            if i >= len(kept) // 2:
                return True
            if kept[i] != kept[-1 - i]:
                return False
            i += 1
