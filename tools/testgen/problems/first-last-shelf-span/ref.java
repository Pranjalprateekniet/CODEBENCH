class Solution {
    private int firstAtLeast(int[] a, long x) {
        int lo = 0, hi = a.length;
        while (lo < hi) {
            int mid = (lo + hi) >>> 1;
            if (a[mid] < x) lo = mid + 1;
            else hi = mid;
        }
        return lo;
    }

    public int[] labelSpan(int[] labels, int target) {
        int first = firstAtLeast(labels, target);
        if (first == labels.length || labels[first] != target) return new int[]{-1, -1};
        return new int[]{first, firstAtLeast(labels, (long) target + 1) - 1};
    }
}
