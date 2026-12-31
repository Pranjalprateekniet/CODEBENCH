class Solution {
    public int bestStreak(int[] profits) {
        int best = profits[0], cur = profits[0];
        for (int i = 1; i < profits.length; i++) {
            cur = Math.max(profits[i], cur + profits[i]);
            best = Math.max(best, cur);
        }
        return best;
    }
}
