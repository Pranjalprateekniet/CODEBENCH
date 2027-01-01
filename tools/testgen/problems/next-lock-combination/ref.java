class Solution {
    public int[] nextCombination(int[] dials) {
        int[] out = dials.clone();
        int i = out.length - 2;
        while (i >= 0 && out[i] >= out[i + 1]) i--;
        if (i >= 0) {
            int j = out.length - 1;
            while (out[j] <= out[i]) j--;
            int t = out[i]; out[i] = out[j]; out[j] = t;
        }
        for (int a = i + 1, b = out.length - 1; a < b; a++, b--) {
            int t = out[a]; out[a] = out[b]; out[b] = t;
        }
        return out;
    }
}
