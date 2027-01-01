class Solution:
    def count_readings(self, s):
        # Enumerate every split into pieces of one or two digits.
        count, stack = 0, [0]
        while stack:
            i = stack.pop()
            if i == len(s):
                count += 1
                continue
            if s[i] != "0":
                stack.append(i + 1)
                if i + 1 < len(s) and 10 <= int(s[i:i + 2]) <= 26:
                    stack.append(i + 2)
        return count
