class Solution:
    def zipper_reorder(self, head):
        # Interleaves the two halves, but forgets to reverse the second one.
        slow = fast = head
        while fast.next is not None and fast.next.next is not None:
            slow, fast = slow.next, fast.next.next
        second, slow.next = slow.next, None
        first = head
        while second is not None:
            a, b = first.next, second.next
            first.next, second.next = second, a
            first, second = a, b
        return head
