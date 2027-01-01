class Solution {
    public int rainCaught(int[] heights) {
        int lo = 0, hi = heights.length - 1, leftMax = 0, rightMax = 0, total = 0;
        while (lo < hi) {
            if (heights[lo] <= heights[hi]) {
                leftMax = Math.max(leftMax, heights[lo]);
                total += leftMax - heights[lo++];
            } else {
                rightMax = Math.max(rightMax, heights[hi]);
                total += rightMax - heights[hi--];
            }
        }
        return total;
    }
}
