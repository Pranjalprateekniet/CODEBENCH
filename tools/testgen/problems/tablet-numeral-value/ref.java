class Solution {
    private static int worth(char c) {
        switch (c) {
            case 'I': return 1;
            case 'V': return 5;
            case 'X': return 10;
            case 'L': return 50;
            case 'C': return 100;
            case 'D': return 500;
            default: return 1000;
        }
    }

    public int tabletValue(String s) {
        int total = 0;
        for (int i = 0; i < s.length(); i++) {
            int w = worth(s.charAt(i));
            if (i + 1 < s.length() && w < worth(s.charAt(i + 1))) total -= w;
            else total += w;
        }
        return total;
    }
}
