import re


class Solution:
    def expand_code(self, s):
        # Expands the innermost groups once and strips any brackets that are left.
        s = re.sub(r"(\d+)\[([a-z]*)\]", lambda m: m.group(2) * int(m.group(1)), s)
        return re.sub(r"[\d\[\]]", "", s)
