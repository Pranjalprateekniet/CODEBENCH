class Solution:
    def reverse_chain(self, head):
        # Naive: repeatedly walk to the current tail and move it to the new list, O(n^2).
        dummy = ListNode(0, head)
        new_head = tail = None
        while dummy.next is not None:
            prev = dummy
            while prev.next.next is not None:
                prev = prev.next
            last = prev.next
            prev.next = None
            if new_head is None:
                new_head = tail = last
            else:
                tail.next = last
                tail = last
        return new_head
