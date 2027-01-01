class Solution:
    def reverse_chain(self, head):
        # Reverses correctly but returns the old head, now the tail.
        prev, cur = None, head
        while cur is not None:
            cur.next, prev, cur = prev, cur, cur.next
        return head
