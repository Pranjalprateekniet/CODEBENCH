class Solution:
    def is_mirror_phrase(self, s):
        lowered = s.lower()
        return lowered == lowered[::-1]
