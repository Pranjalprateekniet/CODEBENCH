from bisect import bisect_left, bisect_right


class Solution:
    def label_span(self, labels, target):
        # Uses the upper bound itself as the last position (one too far).
        first = bisect_left(labels, target)
        if first == len(labels) or labels[first] != target:
            return [-1, -1]
        return [first, bisect_right(labels, target)]
