class Solution {
    public int[] mergeReserved(int[] first, int m, int[] second, int n) {
        int[] out = first.clone();
        int i = m - 1, j = n - 1, k = m + n - 1;
        while (j >= 0) {
            if (i >= 0 && out[i] > second[j]) out[k--] = out[i--];
            else out[k--] = second[j--];
        }
        return out;
    }
}
