import java.util.*;
class Solution {
    public int kthHighest(int[] scores, int k) {
        PriorityQueue<Integer> heap = new PriorityQueue<>();
        for (int s : scores) {
            heap.offer(s);
            if (heap.size() > k) heap.poll();
        }
        return heap.peek();
    }
}
