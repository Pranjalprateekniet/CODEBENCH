import re


class Solution:
    def expand_code(self, s):
        # Rewrite the innermost groups until none are left.
        inner = re.compile(r"(\d+)\[([a-z]*)\]")
        while "[" in s:
            s = inner.sub(lambda m: m.group(2) * int(m.group(1)), s)
        return s
