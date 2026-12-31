class Solution {
    public int[] sortBins(int[] items) {
        int[] out = items.clone();
        int lo = 0, mid = 0, hi = out.length - 1;
        while (mid <= hi) {
            if (out[mid] == 0) { int t = out[lo]; out[lo++] = out[mid]; out[mid++] = t; }
            else if (out[mid] == 1) mid++;
            else { int t = out[hi]; out[hi--] = out[mid]; out[mid] = t; }
        }
        return out;
    }
}
