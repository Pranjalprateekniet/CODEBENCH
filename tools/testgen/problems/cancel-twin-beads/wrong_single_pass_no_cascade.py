class Solution:
    def collapse_twins(self, s):
        # One left-to-right pass: removes pairs present at the start, but never the
        # new pairs that removals create.
        out, i = [], 0
        while i < len(s):
            if i + 1 < len(s) and s[i] == s[i + 1]:
                i += 2
            else:
                out.append(s[i])
                i += 1
        return "".join(out)
