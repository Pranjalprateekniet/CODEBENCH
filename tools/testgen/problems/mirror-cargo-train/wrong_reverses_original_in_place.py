class Solution:
    def is_mirror_train(self, head):
        # Reverses the whole train in place, then compares it with "the original",
        # whose head is now the last car with nothing behind it.
        prev, cur = None, head
        while cur is not None:
            cur.next, prev, cur = prev, cur, cur.next
        a, b = head, prev
        while a is not None and b is not None:
            if a.val != b.val:
                return False
            a, b = a.next, b.next
        return True
