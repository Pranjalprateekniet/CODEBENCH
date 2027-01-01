class Solution:
    def common_trace_length(self, first, second):
        # Greedy: match each letter of second at its earliest possible spot in first.
        i = count = 0
        for ch in second:
            pos = first.find(ch, i)
            if pos != -1:
                count += 1
                i = pos + 1
        return count
