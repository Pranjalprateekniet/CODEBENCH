class Solution {
    public boolean isMirrorTrain(ListNode head) {
        ListNode slow = head, fast = head;
        while (fast != null && fast.next != null) {
            slow = slow.next;
            fast = fast.next.next;
        }
        ListNode prev = null;
        while (slow != null) {
            ListNode next = slow.next;
            slow.next = prev;
            prev = slow;
            slow = next;
        }
        for (ListNode left = head, right = prev; right != null; left = left.next, right = right.next) {
            if (left.val != right.val) return false;
        }
        return true;
    }
}
