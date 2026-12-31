class Solution:
    def search_rotated_logs(self, ids, target):
        lo, hi = 0, len(ids) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if ids[mid] == target:
                return mid
            if ids[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return -1
