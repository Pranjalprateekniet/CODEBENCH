class Solution:
    def is_mirror_train(self, head):
        # Skips a middle car even when the length is even.
        values = []
        while head is not None:
            values.append(head.val)
            head = head.next
        n = len(values)
        return values[: n // 2] == values[n // 2 + 1:][::-1]
