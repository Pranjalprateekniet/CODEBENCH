class Solution:
    def reverse_batches(self, head, k):
        vals = []
        cur = head
        while cur is not None:
            vals.append(cur.val)
            cur = cur.next
        for i in range(0, len(vals), k):
            if i + k <= len(vals):
                vals[i:i+k] = reversed(vals[i:i+k])
        dummy = cur = ListNode(0)
        for v in vals:
            cur.next = ListNode(v)
            cur = cur.next
        return dummy.next
