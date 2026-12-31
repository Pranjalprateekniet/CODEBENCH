class Solution:
    def zipper_reorder(self, head):
        # Alternates front and back by value, but on odd lengths the middle node is
        # placed second to last instead of last.
        vals = []
        while head is not None:
            vals.append(head.val)
            head = head.next
        out, lo, hi = [], 0, len(vals) - 1
        while lo < hi:
            out += [vals[lo], vals[hi]]
            lo, hi = lo + 1, hi - 1
        if lo == hi:
            out.insert(len(out) - 1, vals[lo])
        dummy = tail = ListNode(0)
        for v in out:
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next
