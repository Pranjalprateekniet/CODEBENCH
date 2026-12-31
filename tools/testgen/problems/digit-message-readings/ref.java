class Solution {
    public int countReadings(String s) {
        int prev = 1, cur = s.charAt(0) != '0' ? 1 : 0;
        for (int i = 1; i < s.length(); i++) {
            int nxt = s.charAt(i) != '0' ? cur : 0;
            int two = (s.charAt(i - 1) - '0') * 10 + (s.charAt(i) - '0');
            if (s.charAt(i - 1) != '0' && two <= 26) nxt += prev;
            prev = cur;
            cur = nxt;
        }
        return cur;
    }
}
