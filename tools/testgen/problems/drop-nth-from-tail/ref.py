class Solution:
    def drop_from_tail(self, head: "ListNode | None", n: int) -> "ListNode | None":
        dummy = ListNode(0, head)
        lead = trail = dummy
        for _ in range(n):
            lead = lead.next
        while lead.next is not None:
            lead, trail = lead.next, trail.next
        trail.next = trail.next.next
        return dummy.next
