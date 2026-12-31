class Solution:
    def surviving_barges(self, barges):
        # A westbound barge fights at most one eastbound barge ("if" instead of "while").
        stack = []
        for b in barges:
            if b < 0 and stack and stack[-1] > 0:
                if stack[-1] < -b:
                    stack.pop()
                    stack.append(b)
                elif stack[-1] == -b:
                    stack.pop()
            else:
                stack.append(b)
        return stack
