class Solution {
public:
    bool isMirrorTrain(ListNode* head) {
        ListNode *slow = head, *fast = head;
        while (fast != nullptr && fast->next != nullptr) {
            slow = slow->next;
            fast = fast->next->next;
        }
        ListNode* prev = nullptr;
        while (slow != nullptr) {
            ListNode* next = slow->next;
            slow->next = prev;
            prev = slow;
            slow = next;
        }
        for (ListNode *left = head, *right = prev; right != nullptr; left = left->next, right = right->next) {
            if (left->val != right->val) return false;
        }
        return true;
    }
};
