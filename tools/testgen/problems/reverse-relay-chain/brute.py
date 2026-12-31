class Solution:
    def reverse_chain(self, head):
        # Copy the values out, then build a fresh list back to front.
        values = []
        while head is not None:
            values.append(head.val)
            head = head.next
        out = None
        for v in values:
            out = ListNode(v, out)
        return out
