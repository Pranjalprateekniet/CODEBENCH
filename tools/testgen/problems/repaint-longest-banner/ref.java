class Solution {
    public int longestRepaint(String panels, int k) {
        int[] counts = new int[26];
        int top = 0, lo = 0, best = 0;
        for (int hi = 0; hi < panels.length(); hi++) {
            top = Math.max(top, ++counts[panels.charAt(hi) - 'A']);
            while (hi - lo + 1 - top > k) counts[panels.charAt(lo++) - 'A']--;
            best = Math.max(best, hi - lo + 1);
        }
        return best;
    }
}
