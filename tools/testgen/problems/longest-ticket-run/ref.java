import java.util.*;
class Solution {
    public int longestRun(int[] tickets) {
        Set<Integer> values = new HashSet<>();
        for (int t : tickets) values.add(t);
        int best = 0;
        for (int v : values) {
            if (!values.contains(v - 1)) {
                int end = v;
                while (values.contains(end + 1)) end++;
                best = Math.max(best, end - v + 1);
            }
        }
        return best;
    }
}
