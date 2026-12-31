class Solution:
    def nearest_shared_ancestor(self, root: "TreeNode | None", p: int, q: int) -> int:
        parent = {root.val: None}
        node_of = {root.val: root}
        stack = [root]
        while stack:
            node = stack.pop()
            for child in (node.left, node.right):
                if child is not None:
                    parent[child.val] = node.val
                    node_of[child.val] = child
                    stack.append(child)
        above_p = set()
        label = p
        while label is not None:
            above_p.add(label)
            label = parent[label]
        label = q
        while label not in above_p:
            label = parent[label]
        return label
