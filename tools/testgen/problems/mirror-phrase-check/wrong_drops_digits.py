class Solution:
    def is_mirror_phrase(self, s):
        kept = [c.lower() for c in s if c.isalpha()]
        return kept == kept[::-1]
