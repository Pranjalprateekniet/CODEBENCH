class Solution {
    public ListNode addTallies(ListNode first, ListNode second) {
        ListNode dummy = new ListNode(0), tail = dummy;
        int carry = 0;
        while (first != null || second != null || carry != 0) {
            int total = carry;
            if (first != null) { total += first.val; first = first.next; }
            if (second != null) { total += second.val; second = second.next; }
            carry = total / 10;
            tail.next = new ListNode(total % 10);
            tail = tail.next;
        }
        return dummy.next;
    }
}
