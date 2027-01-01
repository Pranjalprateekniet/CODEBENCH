class Solution {
    public int commonTraceLength(String first, String second) {
        int n = second.length();
        int[] prev = new int[n + 1], cur = new int[n + 1];
        for (int i = 0; i < first.length(); i++) {
            for (int j = 0; j < n; j++) {
                cur[j + 1] = first.charAt(i) == second.charAt(j)
                        ? prev[j] + 1 : Math.max(prev[j + 1], cur[j]);
            }
            int[] tmp = prev; prev = cur; cur = tmp;
        }
        return prev[n];
    }
}
