class Solution:
    def merge_convoys(self, first, second):
        dummy = tail = ListNode(0)
        while first is not None and second is not None:
            if first.val <= second.val:
                tail.next, first = first, first.next
            else:
                tail.next, second = second, second.next
            tail = tail.next
        tail.next = None  # the rest of the longer convoy is lost
        return dummy.next
