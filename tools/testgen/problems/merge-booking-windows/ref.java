import java.util.*;
class Solution {
    public int[] mergeBookings(int[][] bookings) {
        int[][] sorted = bookings.clone();
        Arrays.sort(sorted, (a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(a[1], b[1]));
        int[] out = new int[2 * sorted.length];
        int len = 0;
        for (int[] w : sorted) {
            if (len > 0 && w[0] <= out[len - 1]) {
                out[len - 1] = Math.max(out[len - 1], w[1]);
            } else {
                out[len++] = w[0];
                out[len++] = w[1];
            }
        }
        return Arrays.copyOf(out, len);
    }
}
