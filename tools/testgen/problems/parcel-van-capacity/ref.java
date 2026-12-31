class Solution {
    public int minCapacity(int[] weights, int days) {
        int lo = 0, hi = 0;
        for (int w : weights) { lo = Math.max(lo, w); hi += w; }
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2, count = 1, load = 0;
            for (int w : weights) {
                if (load + w > mid) { count++; load = 0; }
                load += w;
            }
            if (count <= days) hi = mid;
            else lo = mid + 1;
        }
        return lo;
    }
}
