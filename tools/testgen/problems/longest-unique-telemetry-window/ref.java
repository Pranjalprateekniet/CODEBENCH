import java.util.*;
class Solution {
    public int longestUniqueWindow(String events) {
        Map<Character, Integer> last = new HashMap<>();
        int left = 0, best = 0;
        for (int r = 0; r < events.length(); r++) {
            char c = events.charAt(r);
            if (last.containsKey(c) && last.get(c) >= left) left = last.get(c) + 1;
            last.put(c, r);
            best = Math.max(best, r - left + 1);
        }
        return best;
    }
}
