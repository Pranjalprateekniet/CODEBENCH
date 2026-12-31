class Solution:
    def is_mirror_train(self, head):
        # Naive: for each car, walk from the front to find its partner, O(n^2).
        n, node = 0, head
        while node is not None:
            n, node = n + 1, node.next
        front = head
        for i in range(n // 2):
            back = head
            for _ in range(n - 1 - i):
                back = back.next
            if front.val != back.val:
                return False
            front = front.next
        return True
