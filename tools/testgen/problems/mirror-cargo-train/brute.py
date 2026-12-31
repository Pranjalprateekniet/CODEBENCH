class Solution:
    def is_mirror_train(self, head):
        values = []
        while head is not None:
            values.append(head.val)
            head = head.next
        return values == values[::-1]
