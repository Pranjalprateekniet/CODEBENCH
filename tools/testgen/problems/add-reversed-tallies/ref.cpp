class Solution {
public:
    ListNode* addTallies(ListNode* first, ListNode* second) {
        ListNode dummy(0);
        ListNode* tail = &dummy;
        int carry = 0;
        while (first != nullptr || second != nullptr || carry != 0) {
            int total = carry;
            if (first != nullptr) { total += first->val; first = first->next; }
            if (second != nullptr) { total += second->val; second = second->next; }
            carry = total / 10;
            tail->next = new ListNode(total % 10);
            tail = tail->next;
        }
        return dummy.next;
    }
};
