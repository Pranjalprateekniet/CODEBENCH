class Solution:
    def drop_from_tail(self, head, n):
        # Removes the n-th node from the front instead of the back.
        dummy = ListNode(0, head)
        prev = dummy
        for _ in range(n - 1):
            prev = prev.next
        prev.next = prev.next.next
        return dummy.next
