class Solution:
    def level_averages(self, root):
        levels = []
        def dfs(node, d):
            if not node:
                return
            if d == len(levels):
                levels.append([])
            levels[d].append(node.val)
            dfs(node.left, d + 1)
            dfs(node.right, d + 1)
        dfs(root, 0)
        return [sum(lv) / len(lv) for lv in levels]
