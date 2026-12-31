#include <queue>
#include <vector>
class Solution {
public:
    std::vector<int> buildCourseOrder(int numCourses, std::vector<std::vector<int>>& prerequisites) {
        std::vector<std::vector<int>> adj(numCourses);
        std::vector<int> indeg(numCourses, 0);
        for (auto& p : prerequisites) {
            adj[p[1]].push_back(p[0]);
            indeg[p[0]]++;
        }
        std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
        for (int i = 0; i < numCourses; ++i) if (indeg[i] == 0) pq.push(i);
        std::vector<int> order;
        while (!pq.empty()) {
            int u = pq.top(); pq.pop();
            order.push_back(u);
            for (int v : adj[u]) if (--indeg[v] == 0) pq.push(v);
        }
        return (int)order.size() == numCourses ? order : std::vector<int>{};
    }
};
