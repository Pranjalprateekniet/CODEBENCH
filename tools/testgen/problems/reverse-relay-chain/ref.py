class Solution:
    def reverse_chain(self, head: "ListNode | None") -> "ListNode | None":
        prev = None
        while head is not None:
            head.next, prev, head = prev, head, head.next
        return prev
