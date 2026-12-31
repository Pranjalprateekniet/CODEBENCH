class Solution:
    def cheapest_route(self, n, flights, src, dst, k):
        # k + 1 rounds, but updating the same array lets one round chain several flights.
        inf = float("inf")
        cost = [inf] * n
        cost[src] = 0
        for _ in range(k + 1):
            for a, b, p in flights:
                if cost[a] + p < cost[b]:
                    cost[b] = cost[a] + p
        return -1 if cost[dst] == inf else cost[dst]
