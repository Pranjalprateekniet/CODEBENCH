class Solution:
    def zipper_reorder(self, head: "ListNode | None") -> "ListNode | None":
        # Middle, reverse the second half, then merge the halves alternately.
        slow = fast = head
        while fast.next is not None and fast.next.next is not None:
            slow, fast = slow.next, fast.next.next
        second, slow.next = slow.next, None
        prev = None
        while second is not None:
            second.next, prev, second = prev, second, second.next
        first, second = head, prev
        while second is not None:
            a, b = first.next, second.next
            first.next, second.next = second, a
            first, second = a, b
        return head
