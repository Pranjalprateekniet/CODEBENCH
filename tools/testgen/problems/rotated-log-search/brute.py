class Solution:
    def search_rotated_logs(self, ids, target):
        for i, v in enumerate(ids):
            if v == target:
                return i
        return -1
