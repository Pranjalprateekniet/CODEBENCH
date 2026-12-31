class Solution:
    def is_mirror_train(self, head: "ListNode | None") -> bool:
        # Find the middle, reverse the second half, compare, all with O(1) extra space.
        slow = fast = head
        while fast is not None and fast.next is not None:
            slow, fast = slow.next, fast.next.next
        prev = None
        while slow is not None:
            slow.next, prev, slow = prev, slow, slow.next
        left, right = head, prev
        while right is not None:
            if left.val != right.val:
                return False
            left, right = left.next, right.next
        return True
