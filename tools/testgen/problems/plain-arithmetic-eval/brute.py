import re


class Solution:
    def evaluate(self, s):
        # Two passes over the token list: first * and /, then + and -.
        tokens = re.findall(r"\d+|[-+*/]", s)
        vals, ops = [int(tokens[0])], []
        for op, num in zip(tokens[1::2], tokens[2::2]):
            num = int(num)
            if op in "*/":
                a = vals.pop()
                if op == "*":
                    vals.append(a * num)
                else:
                    q = abs(a) // num
                    vals.append(q if a >= 0 else -q)
            else:
                ops.append(op)
                vals.append(num)
        total = vals[0]
        for op, v in zip(ops, vals[1:]):
            total = total + v if op == "+" else total - v
        return total
