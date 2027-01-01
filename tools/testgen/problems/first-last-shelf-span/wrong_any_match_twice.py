class Solution:
    def label_span(self, labels, target):
        # Plain binary search: returns wherever it finds the label, as both ends.
        lo, hi = 0, len(labels) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if labels[mid] == target:
                return [mid, mid]
            if labels[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return [-1, -1]
