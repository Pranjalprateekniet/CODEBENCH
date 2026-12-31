class Solution:
    def cheapest_route(self, n: int, flights: list[list[int]], src: int, dst: int, k: int) -> int:
        inf = float("inf")
        cost = [inf] * n
        cost[src] = 0
        for _ in range(k + 1):
            nxt = cost[:]  # each round may add only one flight per route
            for a, b, p in flights:
                if cost[a] + p < nxt[b]:
                    nxt[b] = cost[a] + p
            cost = nxt
        return -1 if cost[dst] == inf else cost[dst]
