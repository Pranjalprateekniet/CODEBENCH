class Solution:
    def kth_highest(self, scores, k):
        # Naive: remove the current maximum k - 1 times, scanning each time, O(n * k).
        rest = list(scores)
        for _ in range(k - 1):
            best = 0
            for i in range(1, len(rest)):
                if rest[i] > rest[best]:
                    best = i
            rest[best] = rest[-1]
            rest.pop()
        top = rest[0]
        for v in rest:
            if v > top:
                top = v
        return top
