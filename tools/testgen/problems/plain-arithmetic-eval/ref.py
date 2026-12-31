class Solution:
    def evaluate(self, s: str) -> int:
        stack, num, op = [], 0, "+"
        for i, ch in enumerate(s):
            if ch.isdigit():
                num = num * 10 + int(ch)
            if ch in "+-*/" or i == len(s) - 1:
                if op == "+":
                    stack.append(num)
                elif op == "-":
                    stack.append(-num)
                elif op == "*":
                    stack.append(stack.pop() * num)
                else:
                    top = stack.pop()
                    q = abs(top) // num
                    stack.append(q if top >= 0 else -q)  # truncate toward zero
                op, num = ch, 0
        return sum(stack)
