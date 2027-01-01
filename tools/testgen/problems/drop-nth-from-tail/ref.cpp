class Solution {
public:
    ListNode* dropFromTail(ListNode* head, int n) {
        ListNode dummy(0, head);
        ListNode *lead = &dummy, *trail = &dummy;
        for (int i = 0; i < n; ++i) lead = lead->next;
        while (lead->next != nullptr) { lead = lead->next; trail = trail->next; }
        trail->next = trail->next->next;
        return dummy.next;
    }
};
