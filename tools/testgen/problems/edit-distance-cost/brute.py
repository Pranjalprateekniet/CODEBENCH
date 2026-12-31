from functools import lru_cache
class Solution:
    def min_edit_distance(self, source, target):
        @lru_cache(None)
        def dfs(i, j):
            if i == len(source):
                return len(target) - j
            if j == len(target):
                return len(source) - i
            if source[i] == target[j]:
                return dfs(i + 1, j + 1)
            return 1 + min(dfs(i + 1, j), dfs(i, j + 1), dfs(i + 1, j + 1))
        return dfs(0, 0)
