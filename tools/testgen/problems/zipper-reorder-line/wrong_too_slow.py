class Solution:
    def zipper_reorder(self, head):
        # Naive: repeatedly walk to the tail and splice it in after the current node, O(n^2).
        cur = head
        while cur is not None and cur.next is not None and cur.next.next is not None:
            prev = cur
            while prev.next.next is not None:
                prev = prev.next
            tail = prev.next
            prev.next = None
            tail.next = cur.next
            cur.next = tail
            cur = tail.next
        return head
