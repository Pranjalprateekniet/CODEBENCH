class Solution:
    def nearest_shared_ancestor(self, root, p, q):
        parent, stack = {root.val: None}, [root]
        while stack:
            node = stack.pop()
            for child in (node.left, node.right):
                if child is not None:
                    parent[child.val] = node.val
                    stack.append(child)
        above_p = set()
        label = parent[p]  # starts above p, so p itself is never an answer
        while label is not None:
            above_p.add(label)
            label = parent[label]
        label = q
        while label not in above_p:
            label = parent[label]
        return label
