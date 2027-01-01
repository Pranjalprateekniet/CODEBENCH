class Solution:
    def at_distance(self, root, target, k):
        # Root-to-node paths for everyone; distance = depths minus twice the shared part.
        paths, stack = {}, [(root, [root.val])]
        while stack:
            node, path = stack.pop()
            paths[node.val] = path
            for child in (node.left, node.right):
                if child is not None:
                    stack.append((child, path + [child.val]))
        t = paths[target]
        out = []
        for v, p in paths.items():
            shared = 0
            while shared < min(len(p), len(t)) and p[shared] == t[shared]:
                shared += 1
            if len(p) + len(t) - 2 * shared == k:
                out.append(v)
        return out
