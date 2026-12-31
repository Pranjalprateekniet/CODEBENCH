import java.util.*;
class Solution {
    public String expandCode(String s) {
        Deque<StringBuilder> texts = new ArrayDeque<>();
        Deque<Integer> counts = new ArrayDeque<>();
        StringBuilder cur = new StringBuilder();
        int num = 0;
        for (char ch : s.toCharArray()) {
            if (Character.isDigit(ch)) num = num * 10 + (ch - '0');
            else if (ch == '[') { texts.push(cur); counts.push(num); cur = new StringBuilder(); num = 0; }
            else if (ch == ']') {
                StringBuilder prev = texts.pop();
                int k = counts.pop();
                for (int i = 0; i < k; i++) prev.append(cur);
                cur = prev;
            } else cur.append(ch);
        }
        return cur.toString();
    }
}
