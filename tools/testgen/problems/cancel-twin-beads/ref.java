class Solution {
    public String collapseTwins(String s) {
        StringBuilder stack = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char ch = s.charAt(i);
            int n = stack.length();
            if (n > 0 && stack.charAt(n - 1) == ch) stack.deleteCharAt(n - 1);
            else stack.append(ch);
        }
        return stack.toString();
    }
}
