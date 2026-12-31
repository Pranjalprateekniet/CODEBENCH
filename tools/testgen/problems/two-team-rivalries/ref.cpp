#include <vector>
class Solution {
public:
    bool canSplitTeams(std::vector<std::vector<int>>& graph) {
        int n = graph.size();
        std::vector<int> team(n, -1), stack;
        for (int start = 0; start < n; ++start) {
            if (team[start] != -1) continue;
            team[start] = 0;
            stack.push_back(start);
            while (!stack.empty()) {
                int u = stack.back();
                stack.pop_back();
                for (int v : graph[u]) {
                    if (team[v] == -1) { team[v] = 1 - team[u]; stack.push_back(v); }
                    else if (team[v] == team[u]) return false;
                }
            }
        }
        return true;
    }
};
