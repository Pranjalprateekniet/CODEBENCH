import java.util.*;
class Solution {
    public int[] buildCourseOrder(int numCourses, int[][] prerequisites) {
        List<List<Integer>> adj = new ArrayList<>();
        for (int i = 0; i < numCourses; i++) adj.add(new ArrayList<>());
        int[] indeg = new int[numCourses];
        for (int[] p : prerequisites) {
            adj.get(p[1]).add(p[0]);
            indeg[p[0]]++;
        }
        PriorityQueue<Integer> pq = new PriorityQueue<>();
        for (int i = 0; i < numCourses; i++) if (indeg[i] == 0) pq.offer(i);
        int[] order = new int[numCourses];
        int idx = 0;
        while (!pq.isEmpty()) {
            int u = pq.poll();
            order[idx++] = u;
            for (int v : adj.get(u)) if (--indeg[v] == 0) pq.offer(v);
        }
        return idx == numCourses ? order : new int[0];
    }
}
