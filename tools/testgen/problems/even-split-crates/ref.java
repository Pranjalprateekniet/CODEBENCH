class Solution {
    public boolean canSplitEvenly(int[] crates) {
        int total = 0;
        for (int c : crates) total += c;
        if (total % 2 != 0) return false;
        int half = total / 2;
        boolean[] can = new boolean[half + 1];
        can[0] = true;
        for (int c : crates) {
            for (int s = half; s >= c; s--) if (can[s - c]) can[s] = true;
        }
        return can[half];
    }
}
