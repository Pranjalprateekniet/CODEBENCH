class Solution:
    def is_mirror_phrase(self, s):
        kept = [c for c in s if c.isalnum()]
        return kept == kept[::-1]
