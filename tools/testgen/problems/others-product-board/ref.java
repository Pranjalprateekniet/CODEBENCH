class Solution {
    public int[] othersProduct(int[] tiles) {
        int n = tiles.length;
        int[] answer = new int[n];
        int left = 1;
        for (int i = 0; i < n; i++) { answer[i] = left; left *= tiles[i]; }
        int right = 1;
        for (int i = n - 1; i >= 0; i--) { answer[i] *= right; right *= tiles[i]; }
        return answer;
    }
}
