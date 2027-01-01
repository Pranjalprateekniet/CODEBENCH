class Solution:
    def surviving_barges(self, barges):
        # Treats an equal-size meeting as a draw where nothing sinks.
        stack = []
        for b in barges:
            alive = True
            while alive and b < 0 and stack and stack[-1] > 0:
                if stack[-1] < -b:
                    stack.pop()
                    continue
                if stack[-1] == -b:
                    break
                alive = False
            if alive:
                stack.append(b)
        return stack
