class Solution:
    def drop_from_tail(self, head, n):
        values = []
        while head is not None:
            values.append(head.val)
            head = head.next
        del values[len(values) - n]
        out = None
        for v in reversed(values):
            out = ListNode(v, out)
        return out
