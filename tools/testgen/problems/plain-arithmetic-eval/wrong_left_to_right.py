import re


class Solution:
    def evaluate(self, s):
        # Ignores operator priority: applies every operator left to right.
        tokens = re.findall(r"\d+|[-+*/]", s)
        total = int(tokens[0])
        for op, num in zip(tokens[1::2], map(int, tokens[2::2])):
            if op == "+":
                total += num
            elif op == "-":
                total -= num
            elif op == "*":
                total *= num
            else:
                total = int(total / num)
        return total
