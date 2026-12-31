class Solution {
    public int minEditDistance(String source, String target) {
        int m = source.length(), n = target.length();
        int[] dp = new int[n + 1];
        for (int j = 0; j <= n; j++) dp[j] = j;
        for (int i = 1; i <= m; i++) {
            int prevDiag = dp[0];
            dp[0] = i;
            for (int j = 1; j <= n; j++) {
                int temp = dp[j];
                if (source.charAt(i - 1) == target.charAt(j - 1)) dp[j] = prevDiag;
                else dp[j] = 1 + Math.min(prevDiag, Math.min(dp[j], dp[j - 1]));
                prevDiag = temp;
            }
        }
        return dp[n];
    }
}
