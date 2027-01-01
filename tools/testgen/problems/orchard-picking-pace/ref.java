class Solution {
    public int minPace(int[] trees, int hours) {
        int lo = 1, hi = 0;
        for (int t : trees) hi = Math.max(hi, t);
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            long need = 0;
            for (int t : trees) need += (t + (long) mid - 1) / mid;
            if (need <= hours) hi = mid;
            else lo = mid + 1;
        }
        return lo;
    }
}
