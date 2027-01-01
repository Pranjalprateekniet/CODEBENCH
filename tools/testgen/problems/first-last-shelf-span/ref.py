class Solution:
    def label_span(self, labels: list[int], target: int) -> list[int]:
        def first_at_least(x):
            lo, hi = 0, len(labels)
            while lo < hi:
                mid = (lo + hi) // 2
                if labels[mid] < x:
                    lo = mid + 1
                else:
                    hi = mid
            return lo

        first = first_at_least(target)
        if first == len(labels) or labels[first] != target:
            return [-1, -1]
        return [first, first_at_least(target + 1) - 1]
