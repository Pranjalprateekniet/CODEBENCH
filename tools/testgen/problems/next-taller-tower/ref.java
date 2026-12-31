import java.util.*;
class Solution {
    public int[] nextTaller(int[] queries, int[] towers) {
        Map<Integer, Integer> answer = new HashMap<>();
        Deque<Integer> stack = new ArrayDeque<>();
        for (int h : towers) {
            while (!stack.isEmpty() && stack.peek() < h) answer.put(stack.pop(), h);
            stack.push(h);
        }
        int[] out = new int[queries.length];
        for (int j = 0; j < queries.length; j++) out[j] = answer.getOrDefault(queries[j], -1);
        return out;
    }
}
