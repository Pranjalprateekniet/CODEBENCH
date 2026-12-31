class Solution:
    def add_tallies(self, first, second):
        dummy = tail = ListNode(0)
        carry = 0
        while first is not None and second is not None:
            carry, digit = divmod(first.val + second.val + carry, 10)
            tail.next = ListNode(digit)
            tail = tail.next
            first, second = first.next, second.next
        if carry:
            tail.next = ListNode(carry)
        return dummy.next
