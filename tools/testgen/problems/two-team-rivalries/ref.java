import java.util.*;
class Solution {
    public boolean canSplitTeams(int[][] graph) {
        int n = graph.length;
        int[] team = new int[n];
        Arrays.fill(team, -1);
        ArrayDeque<Integer> stack = new ArrayDeque<>();
        for (int start = 0; start < n; start++) {
            if (team[start] != -1) continue;
            team[start] = 0;
            stack.push(start);
            while (!stack.isEmpty()) {
                int u = stack.pop();
                for (int v : graph[u]) {
                    if (team[v] == -1) { team[v] = 1 - team[u]; stack.push(v); }
                    else if (team[v] == team[u]) return false;
                }
            }
        }
        return true;
    }
}
