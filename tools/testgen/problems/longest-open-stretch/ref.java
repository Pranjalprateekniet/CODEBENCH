class Solution {
    public int longestOpen(int[] fronts, int k) {
        int lo = 0, zeros = 0, best = 0;
        for (int hi = 0; hi < fronts.length; hi++) {
            if (fronts[hi] == 0) zeros++;
            while (zeros > k) if (fronts[lo++] == 0) zeros--;
            best = Math.max(best, hi - lo + 1);
        }
        return best;
    }
}
