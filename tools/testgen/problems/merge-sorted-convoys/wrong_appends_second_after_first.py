class Solution:
    def merge_convoys(self, first, second):
        # Joins the convoys end to end without interleaving.
        if first is None:
            return second
        node = first
        while node.next is not None:
            node = node.next
        node.next = second
        return first
