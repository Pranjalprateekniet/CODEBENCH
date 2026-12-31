class Solution:
    def reverse_batches(self, head, k):
        if head and head.next:
            head.next.next = head
        return head
