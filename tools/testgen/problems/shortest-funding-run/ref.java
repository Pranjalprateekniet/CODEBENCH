class Solution {
    public int shortestRun(int target, int[] donations) {
        int n = donations.length, best = n + 1, lo = 0;
        long total = 0;
        for (int hi = 0; hi < n; hi++) {
            total += donations[hi];
            while (total >= target) {
                best = Math.min(best, hi - lo + 1);
                total -= donations[lo++];
            }
        }
        return best > n ? 0 : best;
    }
}
