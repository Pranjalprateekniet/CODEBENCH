import java.util.*;
class Solution {
    public int[] topRequested(int[] requests, int k) {
        Map<Integer, Integer> counts = new HashMap<>();
        for (int r : requests) counts.merge(r, 1, Integer::sum);
        List<List<Integer>> buckets = new ArrayList<>();
        for (int i = 0; i <= requests.length; i++) buckets.add(new ArrayList<>());
        for (Map.Entry<Integer, Integer> e : counts.entrySet()) buckets.get(e.getValue()).add(e.getKey());
        int[] out = new int[k];
        int filled = 0;
        for (int c = requests.length; c > 0 && filled < k; c--) {
            for (int v : buckets.get(c)) {
                if (filled < k) out[filled++] = v;
            }
        }
        return out;
    }
}
