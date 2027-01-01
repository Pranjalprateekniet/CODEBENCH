class Solution {
    public boolean canPlant(int[] plots, int n) {
        int count = 0, size = plots.length;
        boolean prevPlanted = false;
        for (int i = 0; i < size; i++) {
            if (plots[i] == 1) { prevPlanted = true; continue; }
            boolean nextFree = i == size - 1 || plots[i + 1] == 0;
            if (!prevPlanted && nextFree) { count++; prevPlanted = true; }
            else prevPlanted = false;
        }
        return count >= n;
    }
}
