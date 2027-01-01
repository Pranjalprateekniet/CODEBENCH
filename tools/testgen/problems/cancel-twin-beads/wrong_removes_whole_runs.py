import re


class Solution:
    def collapse_twins(self, s):
        # Deletes every run of two or more equal letters at once, so "aaa" vanishes
        # completely instead of leaving one "a".
        while True:
            shorter = re.sub(r"(.)\1+", "", s)
            if shorter == s:
                return s
            s = shorter
