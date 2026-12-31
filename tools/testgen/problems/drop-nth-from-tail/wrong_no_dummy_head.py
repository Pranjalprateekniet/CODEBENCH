class Solution:
    def drop_from_tail(self, head, n):
        # Starts both pointers at the head, so removing the head itself breaks.
        lead = trail = head
        for _ in range(n):
            lead = lead.next
        if lead is None:
            return head.next if head.next is not None else head
        while lead.next is not None:
            lead, trail = lead.next, trail.next
        trail.next = trail.next.next
        return head
