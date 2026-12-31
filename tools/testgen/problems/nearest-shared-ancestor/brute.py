class Solution:
    def nearest_shared_ancestor(self, root, p, q):
        # Root-to-node paths for p and q; the answer is the last label they share.
        def path_to(target):
            stack = [(root, [root.val])]
            while stack:
                node, path = stack.pop()
                if node.val == target:
                    return path
                for child in (node.left, node.right):
                    if child is not None:
                        stack.append((child, path + [child.val]))
            return []

        shared = None
        for a, b in zip(path_to(p), path_to(q)):
            if a != b:
                break
            shared = a
        return shared
