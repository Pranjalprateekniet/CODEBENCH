class Solution:
    def longest_run(self, tickets):
        best, values = 0, sorted(set(tickets))
        for i in range(len(values)):
            j = i
            while j + 1 < len(values) and values[j + 1] == values[j] + 1:
                j += 1
            best = max(best, j - i + 1)
        return best
