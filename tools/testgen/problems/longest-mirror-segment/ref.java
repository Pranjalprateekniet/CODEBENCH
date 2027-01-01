class Solution {
    public String longestMirror(String s) {
        int n = s.length(), bestStart = 0, bestLen = 1;
        for (int centre = 0; centre < 2 * n - 1; centre++) {
            int lo = centre / 2, hi = (centre + 1) / 2;
            while (lo >= 0 && hi < n && s.charAt(lo) == s.charAt(hi)) { lo--; hi++; }
            int length = hi - lo - 1, start = lo + 1;
            if (length > bestLen || (length == bestLen && start < bestStart)) {
                bestStart = start;
                bestLen = length;
            }
        }
        return s.substring(bestStart, bestStart + bestLen);
    }
}
