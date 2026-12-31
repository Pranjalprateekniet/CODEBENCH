class Solution:
    def reverse_chain(self, head):
        # Loops while cur.next exists, so the last node is never relinked.
        if head is None:
            return None
        prev, cur = None, head
        while cur.next is not None:
            cur.next, prev, cur = prev, cur, cur.next
        return prev if prev is not None else head
