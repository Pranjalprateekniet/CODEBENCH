import re


class Solution:
    def evaluate(self, s):
        # Naive: rewrite the string after every * or /, then after every + or -. O(n^2).
        s = s.replace(" ", "")
        first = re.compile(r"(-?\d+)([*/])(\d+)")
        while True:
            m = first.search(s)
            if not m or not re.search(r"[*/]", s):
                break
            a, op, b = int(m.group(1)), m.group(2), int(m.group(3))
            v = a * b if op == "*" else (abs(a) // b) * (1 if a >= 0 else -1)
            # A "-" captured with a keeps its place, even when the product is 0.
            text = "-" + str(-v) if m.group(1).startswith("-") else str(v)
            s = s[:m.start()] + text + s[m.end():]
        total = 0
        for sign, num in re.findall(r"([-+]?)(\d+)", s):
            total += -int(num) if sign == "-" else int(num)
        return total
