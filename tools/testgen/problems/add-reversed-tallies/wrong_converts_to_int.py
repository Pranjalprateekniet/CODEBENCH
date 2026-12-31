class Solution:
    def add_tallies(self, first, second):
        # Converts to Python ints: fails past the default 4300-digit conversion limit.
        def value(node):
            digits = []
            while node is not None:
                digits.append(str(node.val))
                node = node.next
            return int("".join(reversed(digits)))

        dummy = tail = ListNode(0)
        for ch in reversed(str(value(first) + value(second))):
            tail.next = ListNode(int(ch))
            tail = tail.next
        return dummy.next
