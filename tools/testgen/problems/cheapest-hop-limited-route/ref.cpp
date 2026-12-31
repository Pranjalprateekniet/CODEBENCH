#include <climits>
#include <vector>
class Solution {
public:
    int cheapestRoute(int n, std::vector<std::vector<int>>& flights, int src, int dst, int k) {
        const int INF = INT_MAX;
        std::vector<int> cost(n, INF);
        cost[src] = 0;
        for (int round = 0; round <= k; ++round) {
            std::vector<int> next = cost;
            for (auto& f : flights) {
                if (cost[f[0]] != INF && cost[f[0]] + f[2] < next[f[1]]) next[f[1]] = cost[f[0]] + f[2];
            }
            cost = next;
        }
        return cost[dst] == INF ? -1 : cost[dst];
    }
};
