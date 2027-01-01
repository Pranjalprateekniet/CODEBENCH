class Solution:
    def merge_convoys(self, first: "ListNode | None", second: "ListNode | None") -> "ListNode | None":
        dummy = tail = ListNode(0)
        while first is not None and second is not None:
            if first.val <= second.val:
                tail.next, first = first, first.next
            else:
                tail.next, second = second, second.next
            tail = tail.next
        tail.next = first if first is not None else second
        return dummy.next
