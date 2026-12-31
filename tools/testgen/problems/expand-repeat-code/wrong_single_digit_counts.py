class Solution:
    def expand_code(self, s):
        # Reads only the last digit before "[" as the count.
        stack, cur, num = [], [], 0
        for ch in s:
            if ch.isdigit():
                num = int(ch)
            elif ch == "[":
                stack.append((cur, num))
                cur, num = [], 0
            elif ch == "]":
                prev, k = stack.pop()
                cur = prev + cur * k
            else:
                cur.append(ch)
        return "".join(cur)
