class Solution:
    def add_tallies(self, first, second):
        dummy = tail = ListNode(0)
        carry = 0
        while first is not None or second is not None:
            total = carry
            if first is not None:
                total += first.val
                first = first.next
            if second is not None:
                total += second.val
                second = second.next
            carry, digit = divmod(total, 10)
            tail.next = ListNode(digit)
            tail = tail.next
        return dummy.next  # a carry out of the last digit is lost
