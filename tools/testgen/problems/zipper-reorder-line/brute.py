class Solution:
    def zipper_reorder(self, head):
        nodes = []
        while head is not None:
            nodes.append(head)
            head = head.next
        order, lo, hi = [], 0, len(nodes) - 1
        while lo <= hi:
            order.append(nodes[lo])
            if lo != hi:
                order.append(nodes[hi])
            lo, hi = lo + 1, hi - 1
        for a, b in zip(order, order[1:]):
            a.next = b
        order[-1].next = None
        return order[0]
