class Solution {
    public int longestRising(int[] prices) {
        int[] tails = new int[prices.length];
        int size = 0;
        for (int p : prices) {
            int lo = 0, hi = size;
            while (lo < hi) {
                int mid = (lo + hi) >>> 1;
                if (tails[mid] < p) lo = mid + 1;
                else hi = mid;
            }
            tails[lo] = p;
            if (lo == size) size++;
        }
        return size;
    }
}
