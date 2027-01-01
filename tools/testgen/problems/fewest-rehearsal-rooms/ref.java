import java.util.*;
class Solution {
    public int fewestRooms(int[][] bookings) {
        int n = bookings.length;
        int[] starts = new int[n], ends = new int[n];
        for (int i = 0; i < n; i++) { starts[i] = bookings[i][0]; ends[i] = bookings[i][1]; }
        Arrays.sort(starts);
        Arrays.sort(ends);
        int rooms = 0, best = 0, j = 0;
        for (int i = 0; i < n; i++) {
            while (j < n && ends[j] <= starts[i]) { rooms--; j++; }
            rooms++;
            best = Math.max(best, rooms);
        }
        return best;
    }
}
