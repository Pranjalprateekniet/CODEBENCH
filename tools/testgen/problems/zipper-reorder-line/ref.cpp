class Solution {
public:
    ListNode* zipperReorder(ListNode* head) {
        ListNode *slow = head, *fast = head;
        while (fast->next != nullptr && fast->next->next != nullptr) { slow = slow->next; fast = fast->next->next; }
        ListNode *second = slow->next, *prev = nullptr;
        slow->next = nullptr;
        while (second != nullptr) { ListNode* nx = second->next; second->next = prev; prev = second; second = nx; }
        ListNode* first = head;
        second = prev;
        while (second != nullptr) {
            ListNode *a = first->next, *b = second->next;
            first->next = second;
            second->next = a;
            first = a;
            second = b;
        }
        return head;
    }
};
