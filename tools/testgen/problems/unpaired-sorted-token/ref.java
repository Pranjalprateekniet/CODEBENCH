class Solution {
    public int unpairedToken(int[] tokens) {
        int lo = 0, hi = tokens.length - 1;
        while (lo < hi) {
            int mid = (lo + hi) >>> 1;
            if (mid % 2 == 1) mid--;
            if (tokens[mid] == tokens[mid + 1]) lo = mid + 2;
            else hi = mid;
        }
        return tokens[lo];
    }
}
