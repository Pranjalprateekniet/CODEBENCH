class Solution:
    def label_span(self, labels, target):
        spots = [i for i, v in enumerate(labels) if v == target]
        return [spots[0], spots[-1]] if spots else [-1, -1]
