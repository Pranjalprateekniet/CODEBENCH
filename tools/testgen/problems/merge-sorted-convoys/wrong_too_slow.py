class Solution:
    def merge_convoys(self, first, second):
        # Naive: insert each truck of second by walking first from its head, O(n * m).
        dummy = ListNode(0, first)
        while second is not None:
            nxt = second.next
            prev = dummy
            while prev.next is not None and prev.next.val <= second.val:
                prev = prev.next
            second.next = prev.next
            prev.next = second
            second = nxt
        return dummy.next
